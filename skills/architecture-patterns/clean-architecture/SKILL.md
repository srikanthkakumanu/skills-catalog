---
name: clean-architecture
description: >
  Use when the project follows, or the design-style skill selected, Clean Architecture
  (Robert C. Martin) — packages like entity/, usecase/, adapter/, config/, or classes named
  *Interactor, *InputBoundary, *OutputBoundary, *Presenter, *Gateway. Keeps entities and use cases
  free of Spring/JPA and enforces the inward dependency rule.
---

# Clean Architecture

## Package Structure

```
src/main/java/com/example/<context>/
├── entity/                    ← Ring 1: enterprise rules. Plain Java.
├── usecase/                   ← Ring 2: application rules. Plain Java, NO Spring annotations.
│   ├── port/<X>Gateway        ← outbound interface owned by this ring
│   ├── common/                ← <X>Result, <X>OutputBoundary, NotFound exception
│   └── <usecase>/             ← <UseCase>Request, <UseCase>InputBoundary, <UseCase>Interactor
├── adapter/                   ← Ring 3: interface adapters
│   ├── web/                   ← controller, presenter, view model, exception handler
│   └── persistence/           ← JPA entities, Spring Data repo, Jpa<X>Gateway
└── config/                    ← Ring 4: the only place interactors become beans
```

Dependencies point inward only: `config → adapter → usecase → entity`.

## Entities — enterprise rules

Entities enforce invariants that hold for every use case. No `jakarta.persistence`, no Spring.

```java
public final class Order {
    private final List<OrderLine> lines = new ArrayList<>();
    private OrderStatus status = OrderStatus.DRAFT;

    public void place() {
        if (lines.isEmpty()) throw new BusinessRuleException("An order needs at least one line");
        status = OrderStatus.PLACED;
    }
}
```

## Use cases — one interactor per action

Each use case has three types: a request record, an input boundary (what the controller calls)
and an interactor (the implementation). The interactor talks to the outside only through the
gateway and the output boundary, and hands out plain result data — never the entity.

```java
public interface PlaceOrderInputBoundary {
    void execute(PlaceOrderRequest request, OrderOutputBoundary output);
}

public class PlaceOrderInteractor implements PlaceOrderInputBoundary {   // no @Service
    private final OrderGateway gateway;

    public PlaceOrderInteractor(OrderGateway gateway) { this.gateway = gateway; }

    @Override
    public void execute(PlaceOrderRequest request, OrderOutputBoundary output) {
        Order order = Order.draft(request.customerId());
        request.lines().forEach(l -> order.addLine(l.productId(), l.quantity(), l.unitPrice()));
        order.place();
        output.present(OrderResult.from(gateway.save(order)));
    }
}
```

The gateway lives in `usecase.port`, so the dependency points inward:

```java
public interface OrderGateway {
    Order save(Order order);
    Optional<Order> findById(UUID id);
}
```

## Adapters — presenters and gateways

- **Presenter per request.** The controller creates a new presenter for each call, passes it to
  the interactor, then returns `presenter.viewModel()`. Presenters format (e.g. money as `"25.50 USD"`).
- **Gateway implementation** maps between the entity and separate JPA classes.

```java
@RestController
class OrderController {
    private final PlaceOrderInputBoundary placeOrder;

    @PostMapping("/orders")
    ResponseEntity<OrderViewModel> place(@RequestBody @Valid PlaceOrderBody body) {
        var presenter = new OrderPresenter();
        placeOrder.execute(body.toRequest(), presenter);
        return ResponseEntity.status(HttpStatus.CREATED).body(presenter.viewModel());
    }
}
```

## Config — wiring the inner rings

Interactors carry no annotations; `config/` creates them as beans
([template](templates/UseCaseConfig.java)). Transactions: wrap the interactor bean with a
`TransactionTemplate` decorator in `config/`, or make the gateway method transactional — never put
`@Transactional` on the interactor.

## Tests

- Entity tests — plain JUnit.
- Interactor tests against an in-memory gateway and a capturing presenter — no Spring, no DB.
- One end-to-end API test per use case (`@SpringBootTest` + Testcontainers).

## Verify

`python3 <design-style>/scripts/check_style.py src/main/java/com/example/<context> --style clean`

## Templates

[`UseCase.java`](templates/UseCase.java) (request, input boundary, interactor, output boundary,
gateway) · [`UseCaseConfig.java`](templates/UseCaseConfig.java).

## Gotchas
- Agent annotates interactors with `@Service`/`@Transactional` — they must stay plain Java; wire them in `config/`
- Agent puts the gateway interface in `adapter/` — it belongs to `usecase.port` so the dependency points inward
- Agent returns the entity from the interactor or exposes it to the controller — return a result record via the output boundary
- Agent shares one presenter bean across requests — presenters hold per-request state; create one per call
- Agent reuses the JPA entity as the Clean entity — keep separate classes and map in the gateway adapter
- Agent applies Clean ceremony to plain CRUD with no rules — the design-style skill should have picked `fdd`; flag it instead of adding boundaries
- Agent adds both Clean rings and hexagonal `port/in`/`port/out` — choose one dependency style per application
