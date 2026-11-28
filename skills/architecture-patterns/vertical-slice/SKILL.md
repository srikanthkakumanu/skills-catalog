---
name: vertical-slice
description: >
  Use when the project follows, or the design-style skill selected, feature slices (vertical
  slices, feature folders, "FDD") — one package per user-facing capability with its request,
  handler and controller, plus a shared/ package — either on anemic shared entities (fdd) or on a
  DDD domain model (ddd-fdd). Enforces feature isolation and keeps rules on the aggregate in the
  combined style.
---

# Vertical Slices (Feature Folders)

"FDD" in this catalog means feature-based code organization, not Feature-Driven Development (the
Agile process).

## Two variants

| | `fdd` (pure slices) | `ddd-fdd` (slices on a domain model) |
|---|---|---|
| Rules live in | each handler | the aggregate |
| Entities | anemic JPA entities in `shared/` | framework-free `domain/` model + separate JPA classes in `infra/` |
| Handler does | validate, apply rules, persist | load → call aggregate method → save |
| Change a shared rule | every handler that applies it | one place (the aggregate) |
| Pick when | CRUD-heavy, small team, speed | complex rules **and** many features |

## Package Structure

```
fdd                                            ddd-fdd
com/example/<app>/                             com/example/<context>/
├── <capability>/                              ├── domain/        aggregate, value objects, port
│   ├── <Capability>Request                    ├── infra/         JPA classes, adapter for the port
│   ├── <Capability>Handler                    ├── features/
│   └── <Capability>Controller                 │   └── <capability>/  Request, Handler, Controller
└── shared/   entities, repository, response,  └── shared/        response, exception handler
              exceptions, exception handler
```

Name folders after the capability the user sees (`approveclaim/`, not `claimservice/`).

## Rules

- **Features never import each other.** Share only through `shared/` (and `domain/` in `ddd-fdd`).
  Adding or deleting a capability touches one folder.
- **`shared/` stays small** — only what every feature truly needs. A type used by two features
  is not automatically shared; duplicate small DTOs rather than couple slices.
- **Scope the exception handler** to the slice root: `@RestControllerAdvice(basePackages = "com.example.<app>")`.
- **Explicit bean names** when slices in different contexts share class names
  (`@Component("billingPlaceOrderHandler")`).
- In `ddd-fdd`, **handlers hold no business rule** — if you write an `if` about business state in a
  handler, it belongs on the aggregate.

## Handler — `ddd-fdd`

```java
@Component
class CancelOrderHandler {
    private final OrderRepository orders;          // domain port, not Spring Data

    CancelOrderHandler(OrderRepository orders) { this.orders = orders; }

    @Transactional
    OrderResponse handle(UUID id) {
        Order order = orders.findById(id).orElseThrow(() -> new OrderNotFoundException(id));
        order.cancel();                            // the aggregate rejects cancelling a shipped order
        return OrderResponse.from(orders.save(order));
    }
}
```

## Handler — `fdd`

```java
@Component
class ShipOrderHandler {
    private final FddOrderRepository orders;       // Spring Data directly — accepted in pure slices

    @Transactional
    OrderResponse handle(UUID id) {
        FddOrder order = orders.findById(id).orElseThrow(() -> new ResourceNotFoundException(id));
        if (order.getStatus() != OrderStatus.PLACED) {
            throw new BusinessRuleException("Only a placed order can be shipped");  // rule owned by this slice
        }
        order.setStatus(OrderStatus.SHIPPED);
        return OrderResponse.from(order);
    }
}
```

## Tests

- `fdd`: one end-to-end API test per feature (handlers need the repository).
- `ddd-fdd`: pure aggregate tests (no Spring) + one API test per feature.

## Verify

`python3 <design-style>/scripts/check_style.py src/main/java/com/example/<app> --style fdd`
(or `--style ddd-fdd` for the combined variant).

## Templates

[`FeatureSlice.java`](templates/FeatureSlice.java) — request, handler and controller for one slice.

## Gotchas
- Agent imports one feature's handler or request from another feature — extract to `shared/` or let each slice own its copy
- Agent grows `shared/` into a hidden service layer — keep it to entities, response shapes and exceptions
- Agent copies the same business rule into several `fdd` handlers — when it recurs, move to `ddd-fdd` and put it on the aggregate
- Agent puts business `if`s in a `ddd-fdd` handler — move them onto the aggregate
- Agent adds an application-service layer between controller and handler — the handler is the use case
- Agent leaves the exception handler global — scope it to the slice root package so it doesn't hijack other contexts
