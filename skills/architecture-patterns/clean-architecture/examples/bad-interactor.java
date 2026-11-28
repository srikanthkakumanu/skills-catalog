// ❌ BAD — "Clean" names, but every ring rule is broken

package com.example.order.usecase.placeorder;

import com.example.order.adapter.persistence.OrderJpaEntity;      // inner ring imports outer ring
import com.example.order.adapter.persistence.OrderJpaRepository;  // gateway interface not owned by usecase
import com.example.order.adapter.web.OrderViewModel;              // use case knows the web format
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service                                                          // framework annotation on an interactor
@Transactional
public class PlaceOrderInteractor {

    private final OrderJpaRepository repository;                  // Spring Data repo injected directly

    public PlaceOrderInteractor(OrderJpaRepository repository) {
        this.repository = repository;
    }

    public OrderViewModel execute(PlaceOrderRequest request) {     // returns a view model: no output boundary
        OrderJpaEntity order = new OrderJpaEntity();                // JPA entity used as the business entity
        if (request.lines().isEmpty()) {                            // enterprise rule lives in the interactor
            throw new IllegalArgumentException("empty");
        }
        order.setStatus("PLACED");
        return OrderViewModel.from(repository.save(order));        // presenter work done in the use case
    }
}
