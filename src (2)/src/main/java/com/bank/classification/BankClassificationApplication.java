package com.bank.classification;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.ConfigurationPropertiesScan;

@SpringBootApplication
@ConfigurationPropertiesScan
public class BankClassificationApplication {
    public static void main(String[] args) {
        SpringApplication.run(BankClassificationApplication.class, args);
    }
}
