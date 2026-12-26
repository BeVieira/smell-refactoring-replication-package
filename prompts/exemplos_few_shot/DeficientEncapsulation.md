<!--
  Exemplos few-shot (escritos por Claude, sinteticos, FORA dos quatro projetos do experimento).
  Formato: pares "codigo de entrada" -> "codigo refatorado", com a mesma forma de resposta pedida ao modelo.
  Aqui a unidade e uma classe inteira que acessa membros nao publicos (prefixo _) de outros objetos.
-->
### Example 1

Input code:
```python
class ReportPrinter:
    def __init__(self, ledger):
        self.ledger = ledger

    def print_summary(self):
        for entry in self.ledger._entries:
            print(entry._label, entry._amount)
        print("total:", self.ledger._compute_total())
```

Refactored code:
```python
class ReportPrinter:
    def __init__(self, ledger):
        self.ledger = ledger

    def print_summary(self):
        for entry in self.ledger.entries():
            print(entry.label, entry.amount)
        print("total:", self.ledger.total())
```

### Example 2

Input code:
```python
class CacheWarmer:
    def __init__(self, cache, loader):
        self.cache = cache
        self.loader = loader

    def warm(self, keys):
        for key in keys:
            if key not in self.cache._store:
                self.cache._store[key] = self.loader._fetch(key)
        self.cache._hits = 0
```

Refactored code:
```python
class CacheWarmer:
    def __init__(self, cache, loader):
        self.cache = cache
        self.loader = loader

    def warm(self, keys):
        for key in keys:
            if not self.cache.contains(key):
                self.cache.put(key, self.loader.fetch(key))
        self.cache.reset_stats()
```
