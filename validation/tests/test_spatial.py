# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.

"""The spatial role on a field, as the core schema accepts and rejects it."""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

_SCHEMA = json.loads((Path(__file__).parents[2] / "core-spec" / "ossie-schema.json").read_text(encoding="utf-8"))

# The same cases are pinned for the schema in validation/tests/test_spatial.py and for
# the SDK in python/tests/test_spatial.py, so keep the two lists the same.
VALID = [
    {"type": "Point"},
    {"type": "Line", "srid": 3857},
    {"type": "Polygon", "srid": 4326},
    {"type": "Point", "crs": "OGC:CRS84"},
    {"type": "Polygon", "srid": 4326.0},
    {"type": "SpatialIndex", "index": {"system": "H3"}},
    {"type": "SpatialIndex", "index": {"system": "QUADBIN", "resolution": 0}},
    {"type": "SpatialIndex", "index": {"system": "MY_GRID", "resolution": 12}},
    {"type": "SpatialIndex", "index": {"system": "H3", "resolution": 8.0}},
]

INVALID = [
    {},
    {"srid": 4326},
    {"index": {"system": "H3"}},
    {"type": "Hexagon"},
    {"type": "polygon"},
    {"type": "Raster"},
    {"type": "Point", "srid": 0},
    {"type": "Point", "srid": 4326.5},
    {"type": "Point", "srid": True},
    {"type": "Point", "srid": "4326"},
    {"type": "Point", "crs": ""},
    {"type": "Point", "srid": 4326, "crs": "EPSG:4326"},
    {"type": "Point", "index": {"system": "H3"}},
    {"type": "Point", "multi": True},
    {"type": "SpatialIndex"},
    {"type": "SpatialIndex", "index": {}},
    {"type": "SpatialIndex", "index": {"system": ""}},
    {"type": "SpatialIndex", "index": {"resolution": 8}},
    {"type": "SpatialIndex", "index": {"system": "H3", "resolution": -1}},
    {"type": "SpatialIndex", "index": {"system": "H3", "resolution": "8"}},
    {"type": "SpatialIndex", "index": {"system": "H3", "resolution": 8.5}},
    {"type": "SpatialIndex", "index": {"system": "H3", "parent": 7}},
    {"type": "SpatialIndex", "index": {"system": "H3"}, "srid": 4326},
    {"type": "SpatialIndex", "index": {"system": "H3"}, "crs": "OGC:CRS84"},
]


def _errors(spatial: dict) -> list:
    document = {
        "version": _SCHEMA["properties"]["version"]["const"],
        "name": "m",
        "datasets": [
            {
                "name": "d",
                "source": "s",
                "fields": [{"name": "f", "expression": {"sql": "f"}, "dimension": {"spatial": spatial}}],
            }
        ],
    }
    return list(Draft202012Validator(_SCHEMA).iter_errors(document))


@pytest.mark.parametrize("spatial", VALID)
def test_schema_accepts(spatial: dict) -> None:
    assert _errors(spatial) == []


@pytest.mark.parametrize("spatial", INVALID)
def test_schema_rejects(spatial: dict) -> None:
    assert _errors(spatial) != []


@pytest.mark.parametrize("datatype", ["Geometry", "Geography"])
def test_spatial_data_types_are_in_the_enum(datatype: str) -> None:
    assert datatype in _SCHEMA["$defs"]["DataType"]["enum"]
