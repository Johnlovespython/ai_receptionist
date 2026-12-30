from functools import lru_cache

import numpy as np
from langchain_core.embeddings import Embeddings

from app.config import settings


class SmallEmbeddings(Embeddings):
    """Multilingual E5-small on ONNX Runtime, for servers with 512 MB of memory.

    It tokenizes with SentencePiece directly, because the usual fast tokenizer needs
    about 270 MB for the same vocabulary.
    """

    REPO = "Xenova/multilingual-e5-small"
    BATCH = 1  # Keeps peak memory low while indexing.
    MAX_TOKENS = 510
    BOS, PAD, EOS, UNKNOWN = 0, 1, 2, 3

    def __init__(self):
        import onnxruntime
        from huggingface_hub import hf_hub_download
        from sentencepiece import SentencePieceProcessor

        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = 1
        options.enable_cpu_mem_arena = False
        self._tokenizer = SentencePieceProcessor(
            model_file=hf_hub_download("intfloat/multilingual-e5-small", "sentencepiece.bpe.model")
        )
        self._session = onnxruntime.InferenceSession(
            hf_hub_download(self.REPO, "onnx/model_quantized.onnx"),
            options,
            providers=["CPUExecutionProvider"],
        )
        self._inputs = {item.name for item in self._session.get_inputs()}

    def tokenize(self, text: str) -> list[int]:
        # XLM-RoBERTa ids are SentencePiece ids shifted by one, with its own special tokens.
        pieces = self._tokenizer.encode(" ".join(text.split()))[: self.MAX_TOKENS]
        return [self.BOS, *(piece + 1 if piece else self.UNKNOWN for piece in pieces), self.EOS]

    def _embed(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for start in range(0, len(texts), self.BATCH):
            rows = [self.tokenize(text) for text in texts[start : start + self.BATCH]]
            ids = np.full((len(rows), max(map(len, rows))), self.PAD, dtype=np.int64)
            for index, row in enumerate(rows):
                ids[index, : len(row)] = row
            mask = (ids != self.PAD).astype(np.int64)
            feed = {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
            hidden = self._session.run(
                None, {name: value for name, value in feed.items() if name in self._inputs}
            )[0]
            mean = (hidden * mask[..., None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)
            vectors += (mean / np.linalg.norm(mean, axis=1, keepdims=True)).tolist()
        return vectors

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed([f"passage: {text}" for text in texts])

    def embed_query(self, text: str) -> list[float]:
        return self._embed([f"query: {text}"])[0]


@lru_cache(maxsize=1)
def get_embeddings() -> Embeddings:
    if settings.lite_mode:
        return SmallEmbeddings()
    from langchain_huggingface import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(
        model_name=settings.embedding_model,
        encode_kwargs={"normalize_embeddings": True},
    )
