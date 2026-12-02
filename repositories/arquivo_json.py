import json
import os
from tempfile import NamedTemporaryFile


def gravar_json(caminho, dados):
    pasta = os.path.dirname(os.path.abspath(caminho))
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=pasta, delete=False
    ) as arquivo:
        temporario = arquivo.name
        try:
            json.dump(dados, arquivo, indent=4, ensure_ascii=False)
            arquivo.flush()
            os.fsync(arquivo.fileno())
            arquivo.close()
            os.replace(temporario, caminho)
        finally:
            if os.path.exists(temporario):
                os.unlink(temporario)
