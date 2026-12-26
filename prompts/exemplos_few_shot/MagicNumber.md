<!--
  Exemplos few-shot (escritos por Claude, sinteticos, FORA dos quatro projetos do experimento).
  Formato: pares "codigo de entrada" -> "codigo refatorado", com a mesma forma de resposta pedida ao modelo.
-->
### Example 1

Input code:
```python
def shipping_cost(weight_kg, distance_km):
    if weight_kg > 20:
        return 15.0 + distance_km * 0.12
    cost = 5.0 + distance_km * 0.08
    if distance_km > 500:
        cost *= 1.25
    return cost
```

Refactored code:
```python
HEAVY_PARCEL_KG = 20
HEAVY_BASE_FEE = 15.0
HEAVY_RATE_PER_KM = 0.12
STANDARD_BASE_FEE = 5.0
STANDARD_RATE_PER_KM = 0.08
LONG_DISTANCE_KM = 500
LONG_DISTANCE_SURCHARGE = 1.25


def shipping_cost(weight_kg, distance_km):
    if weight_kg > HEAVY_PARCEL_KG:
        return HEAVY_BASE_FEE + distance_km * HEAVY_RATE_PER_KM
    cost = STANDARD_BASE_FEE + distance_km * STANDARD_RATE_PER_KM
    if distance_km > LONG_DISTANCE_KM:
        cost *= LONG_DISTANCE_SURCHARGE
    return cost
```

### Example 2

Input code:
```python
class Connection:
    def read_chunk(self, sock):
        data = sock.recv(4096)
        if not data:
            self.retries += 1
            if self.retries > 3:
                raise ConnectionError("peer closed the connection")
        return data
```

Refactored code:
```python
RECV_BUFFER_SIZE = 4096
MAX_EMPTY_READS = 3


class Connection:
    def read_chunk(self, sock):
        data = sock.recv(RECV_BUFFER_SIZE)
        if not data:
            self.retries += 1
            if self.retries > MAX_EMPTY_READS:
                raise ConnectionError("peer closed the connection")
        return data
```
