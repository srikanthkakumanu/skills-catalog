// Template: one feature slice (ddd-fdd variant). Replace <context>, <capability>, <Capability>,
// <Aggregate>. For the pure fdd variant, inject the Spring Data repository from shared/ instead of
// the domain port and keep the rule checks in the handler.
// Each public type goes in its own file; they are shown together here for copying.

// --- features/<capability>/<Capability>Request.java ------------------------------------------
package com.example.<context>.features.<capability>;

import jakarta.validation.constraints.NotNull;
import java.util.UUID;

public record <Capability>Request(@NotNull UUID id /* , other inputs */) {}

// --- features/<capability>/<Capability>Handler.java ------------------------------------------
package com.example.<context>.features.<capability>;

import com.example.<context>.domain.<Aggregate>;
import com.example.<context>.domain.<Aggregate>NotFoundException;
import com.example.<context>.domain.<Aggregate>Repository;   // domain port
import com.example.<context>.shared.<Aggregate>Response;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Component("<context><Capability>Handler")
class <Capability>Handler {

    private final <Aggregate>Repository repository;

    <Capability>Handler(<Aggregate>Repository repository) {
        this.repository = repository;
    }

    @Transactional
    <Aggregate>Response handle(<Capability>Request request) {
        <Aggregate> aggregate = repository.findById(request.id())
                .orElseThrow(() -> new <Aggregate>NotFoundException(request.id()));
        // aggregate.<capabilityMethod>(...);   — the aggregate enforces the rule; no business ifs here
        return <Aggregate>Response.from(repository.save(aggregate));
    }
}

// --- features/<capability>/<Capability>Controller.java ---------------------------------------
package com.example.<context>.features.<capability>;

import com.example.<context>.shared.<Aggregate>Response;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController("<context><Capability>Controller")
class <Capability>Controller {

    private final <Capability>Handler handler;

    <Capability>Controller(<Capability>Handler handler) {
        this.handler = handler;
    }

    @PostMapping("/<resources>/<capability>")
    <Aggregate>Response <capability>(@RequestBody @Valid <Capability>Request request) {
        return handler.handle(request);
    }
}
