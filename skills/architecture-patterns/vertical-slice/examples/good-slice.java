// ✅ GOOD — ddd-fdd: the slice orchestrates, the aggregate owns the rules

// --- features/shiporder/ShipOrderHandler.java ---
package com.example.order.features.shiporder;

import com.example.order.domain.Order;
import com.example.order.domain.OrderNotFoundException;
import com.example.order.domain.OrderRepository;          // domain port — only domain and shared imported
import com.example.order.shared.OrderResponse;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Component
class ShipOrderHandler {

    private final OrderRepository orders;

    ShipOrderHandler(OrderRepository orders) {
        this.orders = orders;
    }

    @Transactional
    OrderResponse handle(java.util.UUID id) {
        Order order = orders.findById(id).orElseThrow(() -> new OrderNotFoundException(id));
        order.ship();                                       // "only a placed order ships" lives here, once
        return OrderResponse.from(orders.save(order));
    }
}

// --- domain/Order.java (excerpt) — framework-free ---
public final class Order {
    public void ship() {
        if (status != OrderStatus.PLACED) {
            throw new DomainException("Only a placed order can be shipped");
        }
        status = OrderStatus.SHIPPED;
    }

    public Money total() {                                 // the discount rule lives here, so every
        Money gross = lines.stream().map(OrderLine::subtotal).reduce(Money.ZERO, Money::add);
        return gross.isGreaterThan(Money.of("500")) ? gross.minusPercent(5) : gross;   // slice gets it
    }
}
