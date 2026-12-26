<!--
  Exemplos few-shot (escritos por Claude, sinteticos, FORA dos quatro projetos do experimento).
  Formato: pares "codigo de entrada" -> "codigo refatorado", com a mesma forma de resposta pedida ao modelo.
-->
### Example 1

Input code:
```python
def classify_ticket(ticket):
    if ticket is None:
        return "invalid"
    if ticket.get("status") == "closed":
        return "archived"
    if ticket.get("priority") == "high":
        if ticket.get("age_days", 0) > 7:
            return "escalate"
        else:
            return "urgent"
    elif ticket.get("priority") == "medium":
        if ticket.get("assignee"):
            return "in_progress"
        else:
            return "triage"
    else:
        return "backlog"
```

Refactored code:
```python
def classify_ticket(ticket):
    if ticket is None:
        return "invalid"
    if ticket.get("status") == "closed":
        return "archived"
    priority = ticket.get("priority")
    if priority == "high":
        return _classify_high_priority(ticket)
    if priority == "medium":
        return "in_progress" if ticket.get("assignee") else "triage"
    return "backlog"


def _classify_high_priority(ticket):
    return "escalate" if ticket.get("age_days", 0) > 7 else "urgent"
```

### Example 2

Input code:
```python
class OrderProcessor:
    def process(self, orders):
        results = []
        for order in orders:
            if order.items:
                total = 0
                for item in order.items:
                    if item.available:
                        total += item.price * item.qty
                    else:
                        self.log.append(f"unavailable: {item.sku}")
                if total > 0:
                    if order.coupon and order.coupon.valid:
                        total -= total * order.coupon.rate
                    results.append((order.id, total))
        return results
```

Refactored code:
```python
class OrderProcessor:
    def process(self, orders):
        results = []
        for order in orders:
            if not order.items:
                continue
            total = self._available_items_total(order)
            if total > 0:
                results.append((order.id, self._apply_coupon(order, total)))
        return results

    def _available_items_total(self, order):
        total = 0
        for item in order.items:
            if item.available:
                total += item.price * item.qty
            else:
                self.log.append(f"unavailable: {item.sku}")
        return total

    def _apply_coupon(self, order, total):
        if order.coupon and order.coupon.valid:
            return total - total * order.coupon.rate
        return total
```
