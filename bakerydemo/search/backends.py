"""
Database search backend that keeps the site search results of the 2022 site (Wagtail 2.16).

Wagtail 2.16's SQLite backend matched the search terms against the index entries of *every*
indexed model and then kept the objects whose primary key equals one of the matched
``object_id`` values, without checking the content type
(wagtail/search/backends/database/sqlite/sqlite.py, ``SQLiteSearchQueryCompiler.search`` in 2.16).
For example, an image whose title matches can bring in the page that has the same id.
The backend in Wagtail 8.1 (modelsearch) filters the entries by content type, so those
results disappear. This backend restores the 2.16 matching on SQLite; other databases use
the stock backend unchanged. See notes/analysis-search.md.
"""
from django.db import connection

from modelsearch.backends.database import SearchBackend as DefaultSearchBackend
from modelsearch.query import MatchAll, Not


def SearchBackend(params):
    backend = DefaultSearchBackend(params)
    if connection.vendor != "sqlite":
        return backend

    from modelsearch.backends.database.sqlite.sqlite import (
        SQLiteFTSIndexEntry,
        SQLiteSearchBackend,
        SQLiteSearchQueryCompiler,
    )
    from modelsearch.backends.database.sqlite.query import MatchExpression, normalize

    if not isinstance(backend, SQLiteSearchBackend):
        # SQLite without FTS5 uses the fallback backend, as before.
        return backend

    class LegacySQLiteSearchQueryCompiler(SQLiteSearchQueryCompiler):
        def search(self, config, start, stop, score_field=None):
            normalized_query = normalize(self.query)
            if isinstance(normalized_query, MatchAll) or score_field is not None:
                return super().search(config, start, stop, score_field=score_field)

            negated = isinstance(normalized_query, Not)
            if negated:
                if isinstance(normalized_query.subquery, MatchAll):
                    return super().search(config, start, stop)
                normalized_query = normalized_query.subquery

            match_expression = MatchExpression(
                self.fields or self.FTS_TABLE_FIELDS,
                self.build_search_query(normalized_query, config=config),
            )
            # As in 2.16: the entries of all content types, not only those of self.queryset.model.
            obj_ids = SQLiteFTSIndexEntry.objects.filter(match_expression).values_list(
                "index_entry__object_id", flat=True
            )
            if negated:
                queryset = self.queryset.exclude(pk__in=obj_ids)
            else:
                queryset = self.queryset.filter(pk__in=obj_ids)
            if not queryset.query.order_by:
                queryset = queryset.order_by("-pk")
            return queryset[start:stop]

    class LegacySQLiteSearchBackend(SQLiteSearchBackend):
        query_compiler_class = LegacySQLiteSearchQueryCompiler

    return LegacySQLiteSearchBackend(params)
