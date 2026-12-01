package dev.srihari.catalog;

import java.time.OffsetDateTime;

public record FreshnessCheck(String status, OffsetDateTime checkedAt, OffsetDateTime updatedAt, int thresholdMinutes, Double ageMinutes) {}
