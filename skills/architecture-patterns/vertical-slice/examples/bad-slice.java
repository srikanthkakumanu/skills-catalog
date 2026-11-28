// ❌ BAD — slices that are coupled to each other and duplicate rules

package com.example.order.shiporder;

import com.example.order.placeorder.PlaceOrderHandler;    // feature imports another feature
import com.example.order.placeorder.PlaceOrderRequest;    // reuses another slice's request type
import com.example.order.shared.FddOrder;
import com.example.order.shared.FddOrderRepository;
import org.springframework.stereotype.Component;

@Component
class ShipOrderHandler {

    private final FddOrderRepository orders;
    private final PlaceOrderHandler placeOrderHandler;     // slices calling slices: hidden coupling

    ShipOrderHandler(FddOrderRepository orders, PlaceOrderHandler placeOrderHandler) {
        this.orders = orders;
        this.placeOrderHandler = placeOrderHandler;
    }

    OrderResponse handle(java.util.UUID id) {
        FddOrder order = orders.findById(id).orElseThrow();
        // Same "total over 500 gets a discount" rule copy-pasted from PlaceOrderHandler —
        // the next change will update one copy and miss the other.
        if (order.total().compareTo(new java.math.BigDecimal("500")) > 0) {
            order.applyDiscount(new java.math.BigDecimal("0.05"));
        }
        order.setStatus(com.example.order.shared.OrderStatus.SHIPPED);  // no state check at all
        return OrderResponse.from(orders.save(order));
    }
}
