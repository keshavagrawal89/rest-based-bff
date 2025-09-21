"""
Field Selection Utility - Key REST BFF feature that replaces GraphQL selection sets.

This module demonstrates how REST APIs can provide GraphQL-like field selection
without the complexity of a full GraphQL implementation.

Usage:
    GET /bff/employees/me?fields=profile,benefits.active
    GET /bff/employees/me?fields=profile.name,profile.email,notifications.urgent
"""

from typing import Dict, Any, List, Set, Optional
import logging

logger = logging.getLogger(__name__)


class FieldSelector:
    """
    Handles field selection for REST responses, similar to GraphQL selection sets.

    Supports:
    - Top-level field selection: fields=profile,benefits
    - Nested field selection: fields=profile.name,benefits.health.plan_name
    - Array field selection: fields=notifications.urgent,reviews.recent
    """

    def __init__(self, max_depth: int = 5, max_fields: int = 50):
        self.max_depth = max_depth
        self.max_fields = max_fields

    def parse_fields(self, fields_param: Optional[str]) -> Set[str]:
        """
        Parse the fields parameter into a set of field paths.

        Args:
            fields_param: Comma-separated field paths like "profile,benefits.active"

        Returns:
            Set of field paths
        """
        if not fields_param:
            return set()

        field_paths = set()
        fields = [f.strip() for f in fields_param.split(',')]

        if len(fields) > self.max_fields:
            logger.warning(f"Too many fields requested: {len(fields)}, max: {self.max_fields}")
            fields = fields[:self.max_fields]

        for field in fields:
            if not field:
                continue

            # Check depth
            depth = len(field.split('.'))
            if depth > self.max_depth:
                logger.warning(f"Field path too deep: {field}, max depth: {self.max_depth}")
                continue

            field_paths.add(field)

        return field_paths

    def filter_response(self, data: Dict[str, Any], selected_fields: Set[str]) -> Dict[str, Any]:
        """
        Filter response data based on selected fields.

        Args:
            data: Original response data
            selected_fields: Set of field paths to include

        Returns:
            Filtered response data
        """
        if not selected_fields:
            return data

        # Build field tree from paths
        field_tree = self._build_field_tree(selected_fields)

        # Apply filtering
        return self._apply_field_tree(data, field_tree)

    def _build_field_tree(self, field_paths: Set[str]) -> Dict[str, Any]:
        """
        Build a nested dictionary representing the field selection tree.

        Example:
            fields=profile.name,profile.email,benefits.health
            Returns: {
                'profile': {'name': {}, 'email': {}},
                'benefits': {'health': {}}
            }
        """
        tree = {}

        for path in field_paths:
            parts = path.split('.')
            current = tree

            for i, part in enumerate(parts):
                if part not in current:
                    current[part] = {}

                # If this is the last part, mark as leaf
                if i == len(parts) - 1:
                    current[part] = True
                else:
                    # If it was marked as leaf but we need to go deeper
                    if current[part] is True:
                        current[part] = {}
                    current = current[part]

        return tree

    def _apply_field_tree(self, data: Any, field_tree: Dict[str, Any]) -> Any:
        """
        Recursively apply field tree to data.
        """
        if not isinstance(data, dict):
            return data

        if not field_tree:
            return data

        result = {}

        for key, value in data.items():
            if key in field_tree:
                tree_value = field_tree[key]

                if tree_value is True:
                    # Leaf node - include full value
                    result[key] = value
                elif isinstance(tree_value, dict):
                    # Branch node - recurse
                    if isinstance(value, dict):
                        result[key] = self._apply_field_tree(value, tree_value)
                    elif isinstance(value, list):
                        result[key] = [
                            self._apply_field_tree(item, tree_value)
                            if isinstance(item, dict) else item
                            for item in value
                        ]
                    else:
                        result[key] = value

        return result


# Global instance
field_selector = FieldSelector()


def apply_field_selection(data: Dict[str, Any], fields_param: Optional[str]) -> Dict[str, Any]:
    """
    Convenience function to apply field selection to response data.

    Args:
        data: Response data
        fields_param: Fields query parameter value

    Returns:
        Filtered response data
    """
    if not fields_param:
        return data

    selected_fields = field_selector.parse_fields(fields_param)
    return field_selector.filter_response(data, selected_fields)


# Example usage and tests
if __name__ == "__main__":
    # Test data
    sample_data = {
        "profile": {
            "name": "John Smith",
            "email": "john@company.com",
            "phone": "555-0101",
            "department": "Engineering"
        },
        "benefits": {
            "health": {
                "plan_name": "Premium Health",
                "monthly_cost": 350.00,
                "carrier": "BlueCross"
            },
            "dental": {
                "plan_name": "Dental Plus",
                "monthly_cost": 45.00
            },
            "active": True
        },
        "notifications": [
            {"id": 1, "title": "Review Due", "urgent": True},
            {"id": 2, "title": "Meeting Tomorrow", "urgent": False}
        ],
        "last_login": "2024-01-15T10:30:00Z"
    }

    # Test field selection
    selector = FieldSelector()

    # Test 1: Top-level fields
    fields1 = "profile,benefits"
    result1 = apply_field_selection(sample_data, fields1)
    print("Test 1 - Top-level fields:")
    print(result1)
    print()

    # Test 2: Nested fields
    fields2 = "profile.name,profile.email,benefits.health.plan_name"
    result2 = apply_field_selection(sample_data, fields2)
    print("Test 2 - Nested fields:")
    print(result2)
    print()

    # Test 3: Mixed fields
    fields3 = "profile.name,benefits.active,notifications"
    result3 = apply_field_selection(sample_data, fields3)
    print("Test 3 - Mixed fields:")
    print(result3)