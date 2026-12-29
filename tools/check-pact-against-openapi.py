# Copyright 2000 - 2026 the Confederation of European Paper Industries AISBL ("papiNet") the "Copyright Owner". All rights reserved by the Copyright Owner under the laws of the United States, Belgium, the European Economic Community, and all states, domestic and foreign. For support, more information, or to report implementation bugs, please contact papiNet at https://github.com/papinet/papiNet-API/issues.

"""Check the example interactions of a papiNet Pact file against the OpenAPI document of the same version.

For every interaction in the Pact file, the script:
  * finds the OpenAPI operation matching the request method and path;
  * validates the path parameters against their schemas;
  * checks that every query parameter is declared for the operation, that the
    required ones are present, and validates their values against their schemas;
  * validates the request body against the operation's request body schema;
  * checks that the response status code is documented for the operation;
  * validates the response body against the schema of that status code.
It also lists the OpenAPI operations that have no example in the Pact file.

Supported Pact specification versions: 2.x and 3.x (query given as a string or as a map of values).

Usage:
  python check-pact-against-openapi.py <version-folder>
  python check-pact-against-openapi.py <papiNet-API.yaml> <papiNet.PACT.json>

Examples:
  python check-pact-against-openapi.py ../5.0.0
  python check-pact-against-openapi.py ../5.0.0/papiNet-API.yaml ../5.0.0/stub/papiNet.PACT.json

Requirements (from the tools folder):
  pip install -r requirements.txt

The exit code is 0 when no problem is found, 1 otherwise.
"""

import argparse
import collections
import json
import os
import re
import sys
import urllib.parse

try:
    import yaml
    from jsonschema import Draft202012Validator, FormatChecker
    from referencing import Registry, Resource
    from referencing.jsonschema import DRAFT202012
except ImportError:
    sys.exit("Missing dependencies, run from the tools folder: pip install -r requirements.txt")

BASE_URI = "urn:papinet-api"
HTTP_METHODS = ("get", "put", "post", "delete", "patch", "head", "options")
SUPPORTED_PACT_MAJORS = ("2", "3")
# Endpoints served by the stub but intentionally not part of the OpenAPI document.
NOT_IN_OPENAPI = {"/tokens"}


def find_files(version_folder):
    api_file = os.path.join(version_folder, "papiNet-API.yaml")
    for sub in ("stub", "mock"):
        pact_file = os.path.join(version_folder, sub, "papiNet.PACT.json")
        if os.path.isfile(pact_file):
            return api_file, pact_file
    sys.exit(f"No stub/papiNet.PACT.json or mock/papiNet.PACT.json found in {version_folder}")


def escape_pointer(token):
    return token.replace("~", "~0").replace("/", "~1")


class Checker:
    def __init__(self, api, max_errors):
        self.api = api
        self.max_errors = max_errors
        self.registry = Registry().with_resource(BASE_URI, Resource(contents=api, specification=DRAFT202012))
        self.templates = []
        for path in api.get("paths", {}):
            names = re.findall(r"\{([^}]+)\}", path)
            regex = "^" + re.sub(r"\\\{[^}]+\\\}", "([^/]+)", re.escape(path)) + "$"
            self.templates.append((path, re.compile(regex), names))

    def find_operation(self, method, path):
        """Return the matching path template and the values of its path parameters."""
        for template, regex, names in self.templates:
            match = regex.match(path)
            if match and method.lower() in self.api["paths"][template]:
                values = [urllib.parse.unquote(value) for value in match.groups()]
                return template, dict(zip(names, values))
        return None, {}

    def resolve(self, pointer, node):
        """Follow a local $ref, returning the JSON pointer and content of the target."""
        while isinstance(node, dict) and "$ref" in node:
            ref = node["$ref"]
            if not ref.startswith("#/"):
                raise ValueError(f"unsupported $ref {ref}")
            pointer = ref[1:]
            node = self.api
            for token in pointer[1:].split("/"):
                node = node[token.replace("~1", "/").replace("~0", "~")]
        return pointer, node

    def parameters(self, template, method):
        """Return {(in, name): (schema pointer, parameter)} for an operation, path-level ones included."""
        result = {}
        path_pointer = f"/paths/{escape_pointer(template)}"
        item = self.api["paths"][template]
        for base, node in ((path_pointer, item), (f"{path_pointer}/{method}", item[method])):
            for index, parameter in enumerate(node.get("parameters", [])):
                pointer, parameter = self.resolve(f"{base}/parameters/{index}", parameter)
                result[(parameter["in"], parameter["name"])] = (f"{pointer}/schema", parameter)
        return result

    def validate(self, pointer, instance):
        validator = Draft202012Validator(
            {"$ref": f"{BASE_URI}#{pointer}"}, registry=self.registry, format_checker=FormatChecker()
        )
        errors = sorted(validator.iter_errors(instance), key=lambda e: list(e.absolute_path))
        return errors[: self.max_errors] if self.max_errors else errors

    def all_operations(self):
        return {
            (method.upper(), path)
            for path, item in self.api.get("paths", {}).items()
            for method in item
            if method in HTTP_METHODS
        }


def location(error):
    return "/" + "/".join(map(str, error.absolute_path))


def parse_query(request):
    """Return {name: [values]} from a Pact v2 query string, a Pact v3 query map, or a query in the path."""
    result = collections.defaultdict(list)
    query = request.get("query")
    strings = [request["path"].partition("?")[2]]
    if isinstance(query, str):
        strings.append(query)
    elif isinstance(query, dict):
        for name, values in query.items():
            result[name].extend(values if isinstance(values, list) else [values])
    for string in strings:
        for name, value in urllib.parse.parse_qsl(string, keep_blank_values=True):
            result[name].append(value)
    return result


def coerce(value, schema):
    """Convert a parameter value from its string form to the type its schema expects, when possible."""
    if not isinstance(value, str):
        return value
    kind = schema.get("type")
    try:
        if kind == "integer":
            return int(value)
        if kind == "number":
            return float(value)
    except ValueError:
        return value
    if kind == "boolean" and value in ("true", "false"):
        return value == "true"
    return value


def parameter_value(values, schema):
    if schema.get("type") == "array":
        return [coerce(value, schema.get("items", {})) for value in values]
    return coerce(values[0], schema)


def check_pact_version(pact):
    version = str(pact.get("metadata", {}).get("pactSpecification", {}).get("version", ""))
    if not version:
        print("Warning: the Pact file declares no metadata.pactSpecification.version, assuming 2.0.0")
        return
    if version.split(".")[0] not in SUPPORTED_PACT_MAJORS:
        sys.exit(f"Pact specification version {version} is not supported, only 2.x and 3.x are")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+", help="a version folder, or the OpenAPI file followed by the Pact file")
    parser.add_argument("--max-errors", type=int, default=5,
                        help="maximum errors reported per body (default: 5, 0 for all)")
    args = parser.parse_args()

    if len(args.files) == 1:
        api_file, pact_file = find_files(args.files[0])
    elif len(args.files) == 2:
        api_file, pact_file = args.files
    else:
        parser.error("give either a version folder, or the OpenAPI file and the Pact file")

    with open(api_file, encoding="utf-8") as f:
        api = yaml.safe_load(f)
    with open(pact_file, encoding="utf-8") as f:
        pact = json.load(f)
    check_pact_version(pact)

    checker = Checker(api, args.max_errors)
    stats = collections.Counter()
    problems = []
    covered = set()

    for interaction in pact.get("interactions", []):
        if not isinstance(interaction, dict):
            stats["non-interaction entries (ignored)"] += 1
            continue
        if "request" not in interaction or "response" not in interaction:
            stats["interactions without request or response (ignored)"] += 1
            continue
        request, response = interaction["request"], interaction["response"]
        method, path = request["method"].upper(), request["path"].split("?")[0]
        label = f"{method} {path}  [{interaction.get('description', '?')}]"
        stats["interactions"] += 1

        if path in NOT_IN_OPENAPI:
            stats["interactions on endpoints not in OpenAPI (skipped)"] += 1
            continue
        template, path_values = checker.find_operation(method, path)
        if not template:
            problems.append(f"NO MATCHING OPERATION  {label}")
            continue
        covered.add((method, template))
        operation_pointer = f"/paths/{escape_pointer(template)}/{method.lower()}"
        operation = api["paths"][template][method.lower()]
        parameters = checker.parameters(template, method.lower())

        for name, value in path_values.items():
            if ("path", name) not in parameters:
                problems.append(f"PATH PARAMETER {name} NOT DECLARED  {label}")
                continue
            pointer, parameter = parameters[("path", name)]
            stats["path parameters checked"] += 1
            for error in checker.validate(pointer, coerce(value, parameter.get("schema", {}))):
                problems.append(f"INVALID PATH PARAMETER {name}={value}  {label}: {error.message}")

        query = parse_query(request)
        for name, values in query.items():
            if ("query", name) not in parameters:
                problems.append(f"QUERY PARAMETER {name} NOT DECLARED  {label}")
                continue
            pointer, parameter = parameters[("query", name)]
            schema = parameter.get("schema", {})
            stats["query parameters checked"] += 1
            if len(values) > 1 and schema.get("type") != "array":
                problems.append(f"QUERY PARAMETER {name} REPEATED BUT NOT AN ARRAY  {label}")
                continue
            for error in checker.validate(pointer, parameter_value(values, schema)):
                problems.append(
                    f"INVALID QUERY PARAMETER {name}={'&'.join(map(str, values))}  {label}: {error.message}")
        for (kind, name), (_, parameter) in parameters.items():
            if kind == "query" and parameter.get("required") and name not in query:
                problems.append(f"REQUIRED QUERY PARAMETER {name} MISSING  {label}")

        if "body" in request:
            if "requestBody" not in operation:
                problems.append(f"REQUEST BODY NOT EXPECTED  {label}")
            else:
                content = operation["requestBody"].get("content", {})
                content_type = next(iter(content), None)
                if content_type and "schema" in content[content_type]:
                    stats["request bodies checked"] += 1
                    errors = checker.validate(
                        f"{operation_pointer}/requestBody/content/{escape_pointer(content_type)}/schema",
                        request["body"])
                    for error in errors:
                        problems.append(f"INVALID REQUEST BODY  {label}  at {location(error)}: {error.message}")

        status = str(response.get("status"))
        responses = operation.get("responses", {})
        if status not in responses:
            problems.append(f"STATUS {status} NOT DOCUMENTED  {label}")
            continue
        if "body" in response:
            content = responses[status].get("content", {})
            content_type = next(iter(content), None)
            if not content_type or "schema" not in content[content_type]:
                problems.append(f"RESPONSE BODY NOT EXPECTED FOR STATUS {status}  {label}")
                continue
            stats["response bodies checked"] += 1
            errors = checker.validate(
                f"{operation_pointer}/responses/{status}/content/{escape_pointer(content_type)}/schema",
                response["body"])
            for error in errors:
                problems.append(f"INVALID RESPONSE BODY {status}  {label}  at {location(error)}: {error.message}")

    operations = checker.all_operations()
    missing = sorted(operations - covered)

    print(f"OpenAPI: {api_file}")
    print(f"Pact:    {pact_file}")
    print()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    print(f"  operations with at least one example: {len(operations & covered)} of {len(operations)}")
    for method, path in missing:
        print(f"    no example: {method} {path}")
    print()
    print(f"{len(problems)} problem(s)")
    for problem in problems:
        print(f"  - {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
