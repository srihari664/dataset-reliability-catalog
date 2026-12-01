package dev.srihari.catalog;

import java.time.Duration;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;

public record Dataset(
        String id,
        String name,
        String description,
        String domain,
        Owner owner,
        OffsetDateTime updatedAt,
        int freshnessThresholdMinutes,
        List<UpstreamReference> upstream) {

    public Dataset {
        if (id == null || id.isBlank()) throw new IllegalArgumentException("id is required");
        if (freshnessThresholdMinutes <= 0) throw new IllegalArgumentException("freshness threshold must be positive");
        if (upstream == null) upstream = List.of();
    }

    public FreshnessCheck freshnessAt(Instant now) {
        OffsetDateTime checked = now.atOffset(ZoneOffset.UTC);
        if (updatedAt == null) return new FreshnessCheck("UNKNOWN", checked, null, freshnessThresholdMinutes, null);
        Instant updated = updatedAt.toInstant();
        double age = Math.max(0, Duration.between(updated, now).toMillis() / 60_000.0);
        String status = age <= freshnessThresholdMinutes ? "FRESH" : "STALE";
        return new FreshnessCheck(status, checked, updated.atOffset(ZoneOffset.UTC), freshnessThresholdMinutes, Math.round(age * 100.0) / 100.0);
    }
}
