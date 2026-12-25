
import torch
import torch.nn.functional as F

from transformers import AutoTokenizer, AutoModel



MODEL_NAME = "yiyanghkust/finbert-pretrain"


# __Model__
# FINBERT_MODEL_NAME = "yiyanghkust/finbert-pretrain"
# tokenizer = AutoTokenizer.from_pretrained(FINBERT_MODEL_NAME)
# model = AutoModel.from_pretrained(FINBERT_MODEL_NAME).eval()

class FinBERTEmbedding:

    def __init__(self):

        self.tokenizer = AutoTokenizer.from_pretrained(
            MODEL_NAME,
            use_fast=False
        )

        self.model = AutoModel.from_pretrained(
            MODEL_NAME
        )

        self.model.eval()

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        self.model.to(self.device)

    def generate_embedding(self, text):

        inputs = self.tokenizer(
            text,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt"
        )

        inputs = {
            key: value.to(self.device)
            for key, value in inputs.items()
        }

        with torch.inference_mode():

            outputs = self.model(**inputs)

            # Shape: (batch, tokens, 768)
            token_embeddings = outputs.last_hidden_state

            # Attention mask
            attention_mask = inputs["attention_mask"]

            mask = attention_mask.unsqueeze(-1).float()

            # Mean pooling
            summed_embeddings = (
                token_embeddings * mask
            ).sum(dim=1)

            token_counts = mask.sum(dim=1).clamp(min=1)

            sentence_embedding = (
                summed_embeddings / token_counts
            )

            # Normalize embedding
            sentence_embedding = F.normalize(
                sentence_embedding,
                p=2,
                dim=1
            )

        return sentence_embedding[0].cpu().tolist()


if __name__ == "__main__":

    embedding_model = FinBERTEmbedding()

    text = "The company reported increased revenue."

    vector = embedding_model.generate_embedding(text)

    print("Embedding dimensions:", len(vector))
    print("First 5 values:", vector[:5])
