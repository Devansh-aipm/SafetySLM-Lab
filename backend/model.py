import torch
import torch.nn as nn
from torch.nn import functional as F
from tokenizers import Tokenizer


class Head(nn.Module):
    def __init__(self, head_size, n_embd, block_size, dropout):
        super().__init__()
        self.key = nn.Linear(n_embd, head_size, bias=False)
        self.query = nn.Linear(n_embd, head_size, bias=False)
        self.value = nn.Linear(n_embd, head_size, bias=False)
        self.register_buffer("tril", torch.tril(torch.ones(block_size, block_size)))
        self.dropout = nn.Dropout(dropout)

    def forward(self, x):
        _, t, _ = x.shape
        k = self.key(x)
        q = self.query(x)
        wei = q @ k.transpose(-2, -1) * (k.shape[-1] ** -0.5)
        wei = wei.masked_fill(self.tril[:t, :t] == 0, float("-inf"))
        wei = F.softmax(wei, dim=-1)
        wei = self.dropout(wei)
        v = self.value(x)
        return wei @ v


class MultiHeadAttention(nn.Module):
    def __init__(self, num_heads, head_size, n_embd, block_size, dropout):
        super().__init__()
        self.heads = nn.ModuleList(
            [Head(head_size, n_embd, block_size, dropout) for _ in range(num_heads)]
        )
        self.proj = nn.Linear(n_embd, n_embd)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x):
        out = torch.cat([head(x) for head in self.heads], dim=-1)
        return self.dropout(self.proj(out))


class FeedForward(nn.Module):
    def __init__(self, n_embd, dropout):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_embd, 4 * n_embd),
            nn.GELU(),
            nn.Linear(4 * n_embd, n_embd),
            nn.Dropout(dropout),
        )

    def forward(self, x):
        return self.net(x)


class Block(nn.Module):
    def __init__(self, n_embd, n_head, block_size, dropout):
        super().__init__()
        head_size = n_embd // n_head
        self.sa = MultiHeadAttention(n_head, head_size, n_embd, block_size, dropout)
        self.ffwd = FeedForward(n_embd, dropout)
        self.ln1 = nn.LayerNorm(n_embd)
        self.ln2 = nn.LayerNorm(n_embd)

    def forward(self, x):
        x = x + self.sa(self.ln1(x))
        x = x + self.ffwd(self.ln2(x))
        return x


class SafeSLM(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.vocab_size = config["vocab_size"]
        self.block_size = config["block_size"]
        self.n_embd = config["n_embd"]
        self.n_head = config["n_head"]
        self.n_layer = config["n_layer"]
        self.dropout = config["dropout"]

        self.token_embedding_table = nn.Embedding(self.vocab_size, self.n_embd)
        self.position_embedding_table = nn.Embedding(self.block_size, self.n_embd)
        self.blocks = nn.Sequential(
            *[
                Block(self.n_embd, self.n_head, self.block_size, self.dropout)
                for _ in range(self.n_layer)
            ]
        )
        self.ln_f = nn.LayerNorm(self.n_embd)
        self.lm_head = nn.Linear(self.n_embd, self.vocab_size)

    def forward(self, idx):
        _, t = idx.shape
        token_emb = self.token_embedding_table(idx)
        pos_emb = self.position_embedding_table(torch.arange(t, device=idx.device))
        x = token_emb + pos_emb
        x = self.blocks(x)
        x = self.ln_f(x)
        return self.lm_head(x)

    @torch.no_grad()
    def generate(self, idx, tokenizer, max_new_tokens=160, temperature=0.45, top_k=30):
        self.eval()
        eos_id = tokenizer.token_to_id("<eos>")

        for _ in range(max_new_tokens):
            idx_cond = idx[:, -self.block_size :]
            logits = self(idx_cond)
            logits = logits[:, -1, :] / temperature

            if top_k is not None:
                values, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                logits[logits < values[:, [-1]]] = -float("inf")

            probs = F.softmax(logits, dim=-1)
            idx_next = torch.multinomial(probs, num_samples=1)
            idx = torch.cat((idx, idx_next), dim=1)

            if idx_next.item() == eos_id:
                break

        return idx


class SafeSLMEngine:
    def __init__(self, checkpoint_path, tokenizer_path):
        if torch.backends.mps.is_available():
            self.device = "mps"
        elif torch.cuda.is_available():
            self.device = "cuda"
        else:
            self.device = "cpu"

        self.checkpoint = torch.load(str(checkpoint_path), map_location=self.device)
        self.tokenizer = Tokenizer.from_file(str(tokenizer_path))

        self.config = {
            "vocab_size": self.checkpoint["vocab_size"],
            "block_size": self.checkpoint["block_size"],
            "n_embd": self.checkpoint["n_embd"],
            "n_head": self.checkpoint["n_head"],
            "n_layer": self.checkpoint["n_layer"],
            "dropout": self.checkpoint["dropout"],
        }

        self.model = SafeSLM(self.config)
        self.model.load_state_dict(self.checkpoint["model_state_dict"])
        self.model.to(self.device)
        self.model.eval()

    def info(self):
        return {
            "name": "SafeSLM v2 42M",
            "device": self.device,
            "parameters": sum(p.numel() for p in self.model.parameters()),
            "best_step": self.checkpoint.get("best_step"),
            "best_val_loss": self.checkpoint.get("best_val_loss"),
            **self.config,
        }

    def chat(self, prompt, max_new_tokens=160, temperature=0.45, top_k=30):
        input_text = f"User:\n{prompt}\n\nAssistant:\n"
        input_ids = self.tokenizer.encode(input_text).ids

        eos_id = self.tokenizer.token_to_id("<eos>")
        if input_ids and input_ids[-1] == eos_id:
            input_ids = input_ids[:-1]

        idx = torch.tensor([input_ids], dtype=torch.long, device=self.device)
        generated = self.model.generate(
            idx,
            tokenizer=self.tokenizer,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_k=top_k,
        )

        decoded = self.tokenizer.decode(generated[0].tolist())
        response = decoded.split("Assistant:", 1)[-1]
        if "End" in response:
            response = response.split("End", 1)[0]

        return response.strip()
