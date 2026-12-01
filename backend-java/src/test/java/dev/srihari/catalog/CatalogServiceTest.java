package dev.srihari.catalog;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import org.junit.jupiter.api.Test;
import static org.assertj.core.api.Assertions.assertThat;

class CatalogServiceTest {
    private final CatalogService catalog = new CatalogService(Clock.fixed(Instant.parse("2026-11-30T12:00:00Z"), ZoneOffset.UTC));

    @Test
    void listsStableCatalogAndClassifiesFreshness() {
        DatasetPage page = catalog.list(null, null, null, 20, 0);
        assertThat(page.items()).extracting(DatasetDetail::id).containsExactly("campaign-attribution", "customer-health", "daily-orders");
        assertThat(page.items()).extracting(item -> item.freshness().status()).containsExactly("UNKNOWN", "STALE", "FRESH");
    }

    @Test
    void filtersByOwnerAndSearch() {
        DatasetPage page = catalog.list("daily", "team-commerce", null, 20, 0);
        assertThat(page.items()).extracting(DatasetDetail::id).containsExactly("daily-orders");
    }

    @Test
    void includesUpstreamJobForDatasetDetail() {
        assertThat(catalog.get("customer-health").upstream()).containsExactly(new UpstreamReference("daily-orders", "build_customer_health"));
    }
}
