"""Cliente minimo da API HTTP local do Ollama (/api/generate, sem streaming, sem historico)."""
from __future__ import annotations

import json
import socket
import time
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass
class Resposta:
    status: str  # 'ok' | 'timeout' | 'erro'
    texto: str = ""
    prompt_eval_count: int | None = None
    eval_count: int | None = None
    total_duration: int | None = None
    load_duration: int | None = None
    prompt_eval_duration: int | None = None
    eval_duration: int | None = None
    done_reason: str = ""
    tempo_parede_s: float = 0.0
    erro: str = ""


class Ollama:
    def __init__(self, cfg: dict, semente: int):
        self.url = cfg["url"].rstrip("/")
        self.cfg = cfg
        self.semente = semente

    def _req(self, caminho: str, dados: dict | None, timeout: float):
        req = urllib.request.Request(self.url + caminho, data=None if dados is None else json.dumps(dados).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))

    def versao(self) -> str:
        return self._req("/api/version", None, 10)["version"]

    def digests(self) -> dict[str, str]:
        return {m["name"]: m["digest"] for m in self._req("/api/tags", None, 10)["models"]}

    def digest_de(self, modelo: str) -> str | None:
        d = self.digests()
        return d.get(modelo) or d.get(modelo + ":latest")

    def contexto_modelo(self, modelo: str) -> int | None:
        """Janela de contexto nativa do modelo (/api/show); o Ollama limita num_ctx a ela."""
        try:
            info = self._req("/api/show", {"model": modelo}, 30).get("model_info", {})
            return next((int(v) for k, v in info.items() if k.endswith(".context_length")), None)
        except Exception:  # noqa: BLE001
            return None

    def gerar(self, modelo: str, prompt: str) -> Resposta:
        c = self.cfg
        corpo = {"model": modelo, "prompt": prompt, "stream": False, "keep_alive": c["keep_alive"],
                 "options": {"temperature": c["temperatura"], "seed": self.semente, "num_ctx": c["num_ctx"],
                             "num_predict": c["num_predict"]}}
        t0 = time.monotonic()
        try:
            d = self._req("/api/generate", corpo, c["timeout_s"])
        except (socket.timeout, TimeoutError):
            return Resposta("timeout", tempo_parede_s=time.monotonic() - t0, erro="timeout")
        except urllib.error.URLError as e:
            if isinstance(e.reason, (socket.timeout, TimeoutError)):
                return Resposta("timeout", tempo_parede_s=time.monotonic() - t0, erro="timeout")
            return Resposta("erro", tempo_parede_s=time.monotonic() - t0, erro=str(e))
        except Exception as e:  # noqa: BLE001
            return Resposta("erro", tempo_parede_s=time.monotonic() - t0, erro=repr(e))
        return Resposta("ok", d.get("response", ""), d.get("prompt_eval_count"), d.get("eval_count"),
                        d.get("total_duration"), d.get("load_duration"), d.get("prompt_eval_duration"),
                        d.get("eval_duration"), d.get("done_reason", ""), time.monotonic() - t0)

    def descarregar(self, modelo: str) -> None:
        try:
            self._req("/api/generate", {"model": modelo, "keep_alive": 0}, 30)
        except Exception:  # noqa: BLE001
            pass
