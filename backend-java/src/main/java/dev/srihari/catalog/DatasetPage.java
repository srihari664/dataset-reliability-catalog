package dev.srihari.catalog;

import java.util.List;

public record DatasetPage(List<DatasetDetail> items, int total, int limit, int offset) {}
