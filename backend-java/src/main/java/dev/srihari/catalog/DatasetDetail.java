package dev.srihari.catalog;

import java.time.OffsetDateTime;
import java.util.List;

public record DatasetDetail(String id, String name, String description, String domain, Owner owner, FreshnessCheck freshness, List<UpstreamReference> upstream) {}
