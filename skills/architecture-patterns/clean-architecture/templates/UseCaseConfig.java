package com.example.<context>.config;

import com.example.<context>.usecase.<usecase>.<UseCase>InputBoundary;
import com.example.<context>.usecase.<usecase>.<UseCase>Interactor;
import com.example.<context>.usecase.port.<Entity>Gateway;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.transaction.support.TransactionTemplate;

/**
 * Outermost ring: the only place that turns plain-Java interactors into Spring beans.
 * Transactions are applied here as a decorator, so interactors stay framework-free.
 */
@Configuration
class UseCaseConfig {

    @Bean
    <UseCase>InputBoundary <useCase>(<Entity>Gateway gateway, TransactionTemplate tx) {
        <UseCase>InputBoundary interactor = new <UseCase>Interactor(gateway);
        return (request, output) -> tx.executeWithoutResult(status -> interactor.execute(request, output));
    }
}
