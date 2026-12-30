import re

SENTENCE_END = re.compile(r"[.!?…]+[\"'»”]*\s+|\n+")
CLAUSE_END = re.compile(r"[,;:]\s+")


class TextChunker:
    def __init__(self, first_words: int = 0, clause_length: int = 0, max_length: int = 400):
        self.buffer = ""
        self.first_words = first_words
        self.clause_length = clause_length
        self.max_length = max_length

    def push(self, text: str) -> list[str]:
        self.buffer += text
        chunks = []
        while (end := self._find_end()) is not None:
            chunk, self.buffer = self.buffer[:end].strip(), self.buffer[end:]
            if chunk:
                chunks.append(chunk)
                self.first_words = 0
        return chunks

    def flush(self) -> list[str]:
        chunk, self.buffer = self.buffer.strip(), ""
        return [chunk] if chunk else []

    def _find_end(self) -> int | None:
        ends = []
        if match := SENTENCE_END.search(self.buffer):
            ends.append(match.end())
        if self.first_words:
            words = list(re.finditer(r"\S+\s+", self.buffer))
            if len(words) >= self.first_words:
                ends.append(words[self.first_words - 1].end())
        if self.clause_length and (match := CLAUSE_END.search(self.buffer, self.clause_length)):
            ends.append(match.end())
        if not ends and len(self.buffer) > self.max_length:
            ends.append(self.buffer.rfind(" ", 0, self.max_length) + 1 or self.max_length)
        return min(ends) if ends else None
