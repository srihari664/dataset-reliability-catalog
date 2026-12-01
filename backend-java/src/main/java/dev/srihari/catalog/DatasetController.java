package dev.srihari.catalog;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api/v1/datasets")
public class DatasetController {
    private final CatalogService catalog;

    public DatasetController(CatalogService catalog) {
        this.catalog = catalog;
    }

    @GetMapping
    public DatasetPage list(
            @RequestParam(required = false) String search,
            @RequestParam(required = false) String ownerId,
            @RequestParam(required = false) String freshness,
            @RequestParam(defaultValue = "20") int limit,
            @RequestParam(defaultValue = "0") int offset) {
        try {
            return catalog.list(search, ownerId, freshness, limit, offset);
        } catch (IllegalArgumentException ex) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, ex.getMessage(), ex);
        }
    }

    @GetMapping("/{id}")
    public DatasetDetail get(@PathVariable String id) {
        DatasetDetail detail = catalog.get(id);
        if (detail == null) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Dataset not found");
        return detail;
    }
}
