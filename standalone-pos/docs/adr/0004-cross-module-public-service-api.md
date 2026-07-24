# Cross-module calls use public service APIs

When one Module needs another, it imports that Module's public service API in-process. No reaching into another Module's tables, private models, or private UI components; no mandatory HTTP-to-self. Frontend may use the other Module's public API clients or navigate to its routes.
