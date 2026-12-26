<!--
  Exemplos few-shot (escritos por Claude, sinteticos, FORA dos quatro projetos do experimento).
  Formato: pares "codigo de entrada" -> "codigo refatorado", com a mesma forma de resposta pedida ao modelo
  (um unico bloco python). Comentarios HTML sao removidos antes do envio ao modelo.
-->
### Example 1

Input code:
```python
def build_report_line(order, customer, tax_rate):
    return "Order #" + str(order["id"]) + " for " + customer["first_name"].strip().title() + " " + customer["last_name"].strip().title() + " totals " + format(sum(i["price"] * i["qty"] for i in order["items"]) * (1 + tax_rate), ".2f") + " USD"
```

Refactored code:
```python
def build_report_line(order, customer, tax_rate):
    full_name = f'{customer["first_name"].strip().title()} {customer["last_name"].strip().title()}'
    subtotal = sum(item["price"] * item["qty"] for item in order["items"])
    total = format(subtotal * (1 + tax_rate), ".2f")
    return f'Order #{order["id"]} for {full_name} totals {total} USD'
```

### Example 2

Input code:
```python
class Inventory:
    def low_stock_names(self, products, threshold):
        return sorted([p.name.lower() for p in products if p.quantity is not None and p.quantity < threshold and not p.discontinued and p.warehouse in self.active_warehouses])
```

Refactored code:
```python
class Inventory:
    def low_stock_names(self, products, threshold):
        low_stock = [
            p for p in products
            if p.quantity is not None
            and p.quantity < threshold
            and not p.discontinued
            and p.warehouse in self.active_warehouses
        ]
        return sorted(p.name.lower() for p in low_stock)
```
