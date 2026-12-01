package dev.srihari.catalog;

import java.time.Clock;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import org.springframework.stereotype.Service;

@Service
public class CatalogService {
    private final Clock clock;
    private final List<Dataset> datasets;

    public CatalogService() {
        this(Clock.systemUTC());
    }

    CatalogService(Clock clock) {
        this.clock = clock;
        Owner analytics = new Owner("team-analytics", "Analytics Platform", "analytics@example.test", "Data Platform");
        Owner commerce = new Owner("team-commerce", "Commerce Insights", "commerce@example.test", "Business Intelligence");
        this.datasets = List.of(
                new Dataset("daily-orders", "Daily Orders", "Validated daily order facts for reporting.", "commerce", commerce, OffsetDateTime.of(2026, 11, 30, 9, 0, 0, 0, ZoneOffset.UTC), 1440, List.of()),
                new Dataset("customer-health", "Customer Health Snapshot", "Synthetic customer health indicators derived from order activity.", "analytics", analytics, OffsetDateTime.of(2026, 11, 28, 12, 0, 0, 0, ZoneOffset.UTC), 720, List.of(new UpstreamReference("daily-orders", "build_customer_health"))),
                new Dataset("campaign-attribution", "Campaign Attribution", "Attribution summary for fictional campaign events.", "marketing", analytics, null, 360, List.of()));
    }

    public DatasetPage list(String search, String ownerId, String freshness, int limit, int offset) {
        if (limit < 1 || limit > 100) throw new IllegalArgumentException("limit must be between 1 and 100");
        if (offset < 0) throw new IllegalArgumentException("offset cannot be negative");
        Instant now = clock.instant();
        List<Dataset> filtered = datasets.stream()
                .filter(d -> search == null || search.isBlank() || searchable(d).contains(search.toLowerCase(Locale.ROOT)))
                .filter(d -> ownerId == null || ownerId.equals(d.owner().id()))
                .filter(d -> freshness == null || freshness.equalsIgnoreCase(d.freshnessAt(now).status()))
                .sorted(Comparator.comparing(Dataset::id))
                .toList();
        int from = Math.min(offset, filtered.size());
        int to = Math.min(from + limit, filtered.size());
        List<DatasetDetail> items = filtered.subList(from, to).stream().map(d -> detail(d, now)).toList();
        return new DatasetPage(items, filtered.size(), limit, offset);
    }

    public DatasetDetail get(String id) {
        Instant now = clock.instant();
        return datasets.stream().filter(d -> d.id().equals(id)).findFirst().map(d -> detail(d, now)).orElse(null);
    }

    private DatasetDetail detail(Dataset dataset, Instant now) {
        return new DatasetDetail(dataset.id(), dataset.name(), dataset.description(), dataset.domain(), dataset.owner(), dataset.freshnessAt(now), dataset.upstream());
    }

    private String searchable(Dataset d) {
        return (d.id() + " " + d.name() + " " + d.description() + " " + d.domain()).toLowerCase(Locale.ROOT);
    }
}
