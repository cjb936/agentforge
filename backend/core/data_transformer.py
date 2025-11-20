"""
Data transformation engine
"""

from typing import Dict, Any, List
import structlog

logger = structlog.get_logger()


class DataTransformer:
    """Engine for transforming data in pipelines"""
    
    def transform(
        self,
        data: Any,
        transformation: Dict[str, Any]
    ) -> Any:
        """Apply a transformation to data"""
        transform_type = transformation.get("type")
        
        if transform_type == "filter":
            return self._filter(data, transformation.get("condition", {}))
        elif transform_type == "map":
            return self._map(data, transformation.get("mapping", {}))
        elif transform_type == "aggregate":
            return self._aggregate(data, transformation.get("aggregation", {}))
        elif transform_type == "join":
            return self._join(data, transformation.get("join_config", {}))
        elif transform_type == "sort":
            return self._sort(data, transformation.get("sort_by", ""))
        else:
            logger.warning("unknown_transformation", type=transform_type)
            return data
    
    def _filter(self, data: List[Dict[str, Any]], condition: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Filter data based on condition"""
        field = condition.get("field")
        operator = condition.get("operator", "==")
        value = condition.get("value")
        
        filtered = []
        for item in data:
            item_value = item.get(field)
            
            if operator == "==" and item_value == value:
                filtered.append(item)
            elif operator == "!=" and item_value != value:
                filtered.append(item)
            elif operator == ">" and item_value > value:
                filtered.append(item)
            elif operator == "<" and item_value < value:
                filtered.append(item)
            elif operator == "contains" and value in str(item_value):
                filtered.append(item)
        
        return filtered
    
    def _map(self, data: List[Dict[str, Any]], mapping: Dict[str, str]) -> List[Dict[str, Any]]:
        """Map/rename fields"""
        mapped = []
        for item in data:
            new_item = {}
            for old_key, new_key in mapping.items():
                if old_key in item:
                    new_item[new_key] = item[old_key]
                else:
                    new_item[new_key] = None
            mapped.append(new_item)
        return mapped
    
    def _aggregate(self, data: List[Dict[str, Any]], aggregation: Dict[str, Any]) -> Dict[str, Any]:
        """Aggregate data"""
        group_by = aggregation.get("group_by")
        operations = aggregation.get("operations", {})
        
        # Simple aggregation
        if not group_by:
            result = {}
            for field, op in operations.items():
                values = [item.get(field) for item in data if field in item]
                if op == "sum":
                    result[field] = sum(values)
                elif op == "avg":
                    result[field] = sum(values) / len(values) if values else 0
                elif op == "count":
                    result[field] = len(values)
                elif op == "min":
                    result[field] = min(values) if values else None
                elif op == "max":
                    result[field] = max(values) if values else None
            return result
        
        # Grouped aggregation
        grouped = {}
        for item in data:
            key = item.get(group_by)
            if key not in grouped:
                grouped[key] = []
            grouped[key].append(item)
        
        result = {}
        for key, group_data in grouped.items():
            result[key] = self._aggregate(group_data, {"operations": operations})
        
        return result
    
    def _join(
        self,
        data1: List[Dict[str, Any]],
        join_config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Join two datasets"""
        data2 = join_config.get("data", [])
        on = join_config.get("on")  # Field to join on
        join_type = join_config.get("type", "inner")  # inner, left, right
        
        # Create lookup for data2
        lookup = {}
        for item in data2:
            key = item.get(on)
            if key not in lookup:
                lookup[key] = []
            lookup[key].append(item)
        
        joined = []
        for item1 in data1:
            key = item1.get(on)
            matches = lookup.get(key, [])
            
            if join_type == "inner" and matches:
                for match in matches:
                    joined.append({**item1, **match})
            elif join_type == "left":
                if matches:
                    for match in matches:
                        joined.append({**item1, **match})
                else:
                    joined.append(item1)
        
        return joined
    
    def _sort(self, data: List[Dict[str, Any]], sort_by: str) -> List[Dict[str, Any]]:
        """Sort data"""
        reverse = sort_by.startswith("-")
        field = sort_by.lstrip("-")
        
        return sorted(data, key=lambda x: x.get(field, ""), reverse=reverse)

