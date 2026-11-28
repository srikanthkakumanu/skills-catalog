// Template: one Clean Architecture use case. Replace <Context>, <UseCase>, <Entity>, <Result>.
// Each public type goes in its own file; they are shown together here for copying.

// --- usecase/<usecase>/<UseCase>Request.java -------------------------------------------------
package com.example.<context>.usecase.<usecase>;

public record <UseCase>Request(java.util.UUID id /* , other inputs */) {}

// --- usecase/<usecase>/<UseCase>InputBoundary.java -------------------------------------------
package com.example.<context>.usecase.<usecase>;

import com.example.<context>.usecase.common.<Result>OutputBoundary;

/** What the controller calls. */
public interface <UseCase>InputBoundary {
    void execute(<UseCase>Request request, <Result>OutputBoundary output);
}

// --- usecase/<usecase>/<UseCase>Interactor.java ----------------------------------------------
package com.example.<context>.usecase.<usecase>;

import com.example.<context>.entity.<Entity>;
import com.example.<context>.usecase.common.<Result>;
import com.example.<context>.usecase.common.<Result>OutputBoundary;
import com.example.<context>.usecase.common.NotFoundException;
import com.example.<context>.usecase.port.<Entity>Gateway;

/** Plain Java — no Spring annotations, testable with an in-memory gateway. */
public class <UseCase>Interactor implements <UseCase>InputBoundary {

    private final <Entity>Gateway gateway;

    public <UseCase>Interactor(<Entity>Gateway gateway) {
        this.gateway = gateway;
    }

    @Override
    public void execute(<UseCase>Request request, <Result>OutputBoundary output) {
        <Entity> entity = gateway.findById(request.id())
                .orElseThrow(() -> new NotFoundException(request.id()));
        // entity.<ruleEnforcingMethod>(...);   — the entity enforces the invariant, not this class
        output.present(<Result>.from(gateway.save(entity)));
    }
}

// --- usecase/common/<Result>OutputBoundary.java ----------------------------------------------
package com.example.<context>.usecase.common;

/** What the interactor calls; implemented by a presenter in adapter/web. */
public interface <Result>OutputBoundary {
    void present(<Result> result);
}

// --- usecase/port/<Entity>Gateway.java -------------------------------------------------------
package com.example.<context>.usecase.port;

import com.example.<context>.entity.<Entity>;
import java.util.Optional;
import java.util.UUID;

/** Owned by the use-case ring; implemented by adapter/persistence. */
public interface <Entity>Gateway {
    <Entity> save(<Entity> entity);
    Optional<<Entity>> findById(UUID id);
}
