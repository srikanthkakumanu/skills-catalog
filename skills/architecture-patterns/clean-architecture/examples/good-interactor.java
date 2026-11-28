// ✅ GOOD — dependencies point inward; interactor is plain Java

// --- usecase/placeorder/PlaceOrderInteractor.java ---
package com.example.order.usecase.placeorder;

import com.example.order.entity.Order;                     // inner ring only
import com.example.order.usecase.common.OrderOutputBoundary;
import com.example.order.usecase.common.OrderResult;
import com.example.order.usecase.port.OrderGateway;        // interface owned by this ring

public class PlaceOrderInteractor implements PlaceOrderInputBoundary {

    private final OrderGateway gateway;

    public PlaceOrderInteractor(OrderGateway gateway) {
        this.gateway = gateway;
    }

    @Override
    public void execute(PlaceOrderRequest request, OrderOutputBoundary output) {
        Order order = Order.draft(request.customerId());
        request.lines().forEach(l -> order.addLine(l.productId(), l.quantity(), l.unitPrice()));
        order.place();                                      // the entity enforces "at least one line"
        output.present(OrderResult.from(gateway.save(order))); // plain result, not the entity
    }
}

// --- usecase test: no Spring, no database ---
class PlaceOrderInteractorTest {

    @Test
    void placesAnOrder() {
        var gateway = new InMemoryOrderGateway();
        var presenter = new CapturingPresenter();

        new PlaceOrderInteractor(gateway).execute(PlaceOrderRequest.of("c-1", line("p-1", 2, "12.75")), presenter);

        assertThat(presenter.result().status()).isEqualTo("PLACED");
        assertThat(gateway.count()).isEqualTo(1);
    }
}
