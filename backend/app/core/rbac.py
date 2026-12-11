from enum import Enum
from typing import Dict, FrozenSet, List


class Role(str, Enum):
    OWNER_ADMIN = "owner_admin"
    BRANCH_MANAGER = "branch_manager"
    CASHIER = "cashier"
    INVENTORY_MANAGER = "inventory_manager"
    VERIFICATION_REVIEWER = "reviewer"


ROLE_LABELS: Dict[Role, str] = {
    Role.OWNER_ADMIN: "Owner",
    Role.BRANCH_MANAGER: "Branch Manager",
    Role.CASHIER: "Cashier",
    Role.INVENTORY_MANAGER: "Inventory Manager",
    Role.VERIFICATION_REVIEWER: "Verification Reviewer",
}


ROLE_PERMISSIONS: Dict[Role, FrozenSet[str]] = {
    Role.OWNER_ADMIN: frozenset(
        {
            "branches:read_all",
            "branches:read_rankings",
            "branches:manage",
            "sales:view_company_profit",
            "sales:view_branch",
            "products:read",
            "products:view_cost",
            "products:manage",
            "inventory:read",
            "inventory:view_cost",
            "inventory:manage",
            "inventory:view_consolidated",
            "alerts:view",
            "forecasts:read",
            "festivals:manage",
            "suppliers:read",
            "suppliers:manage",
            "purchase_orders:read",
            "purchase_orders:manage",
            "purchase_orders:approve",
            "purchase_orders:receive",
            "purchase_orders:over_receive",
            "suggestions:view",
            "stock_transfers:read",
            "stock_transfers:manage",
            "stock_transfers:approve",
            "pos:access",
            "pos:create_bill",
            "pos:view_bills",
            "reports:view_all",
            "reports:view_branch",
            "reports:view_inventory",
            "users:manage",
            "settings:manage",
            "verification:submit",
        }
    ),
    Role.BRANCH_MANAGER: frozenset(
        {
            "branches:read_rankings",
            "sales:view_branch",
            "products:read",
            "inventory:read",
            "inventory:manage",
            "alerts:view",
            "forecasts:read",
            "suppliers:read",
            "purchase_orders:read",
            "purchase_orders:manage",
            "suggestions:view",
            "stock_transfers:read",
            "stock_transfers:manage",
            "stock_transfers:approve",
            "pos:access",
            "pos:create_bill",
            "pos:view_bills",
            "reports:view_branch",
        }
    ),
    Role.CASHIER: frozenset(
        {
            "products:read",
            "pos:access",
            "pos:create_bill",
            "pos:view_bills",
        }
    ),
    Role.INVENTORY_MANAGER: frozenset(
        {
            "products:read",
            "products:view_cost",
            "products:manage",
            "inventory:read",
            "inventory:view_cost",
            "inventory:manage",
            "inventory:view_consolidated",
            "alerts:view",
            "forecasts:read",
            "festivals:manage",
            "suppliers:read",
            "suppliers:manage",
            "purchase_orders:read",
            "purchase_orders:manage",
            "purchase_orders:receive",
            "suggestions:view",
            "stock_transfers:read",
            "stock_transfers:manage",
            "stock_transfers:approve",
            "reports:view_inventory",
        }
    ),
    Role.VERIFICATION_REVIEWER: frozenset(
        {
            "verification:review",
            "verification:view_proofs",
        }
    ),
}


ROLE_ALLOWED_SECTIONS: Dict[Role, List[str]] = {
    Role.OWNER_ADMIN: [
        "overview",
        "sales-analytics",
        "branch-performance",
        "products-stock",
        "suppliers",
        "purchase-orders",
        "stock-transfers",
        "demand-forecasting",
        "festival-alerts",
        "pos-billing",
        "branches",
        "verification",
        "users",
        "reports",
        "settings",
    ],
    Role.BRANCH_MANAGER: [
        "overview",
        "sales-analytics",
        "branch-performance",
        "products-stock",
        "suppliers",
        "purchase-orders",
        "stock-transfers",
        "demand-forecasting",
        "festival-alerts",
        "pos-billing",
        "reports",
    ],
    Role.CASHIER: [
        "pos-billing",
    ],
    Role.INVENTORY_MANAGER: [
        "products-stock",
        "suppliers",
        "purchase-orders",
        "stock-transfers",
        "demand-forecasting",
        "festival-alerts",
        "reports",
    ],
    Role.VERIFICATION_REVIEWER: [
        "verification-review",
    ],
}


ROLE_DEFAULT_SECTION: Dict[Role, str] = {
    Role.OWNER_ADMIN: "overview",
    Role.BRANCH_MANAGER: "overview",
    Role.CASHIER: "pos-billing",
    Role.INVENTORY_MANAGER: "products-stock",
    Role.VERIFICATION_REVIEWER: "verification-review",
}


def get_permissions_for_role(role: Role) -> List[str]:
    return sorted(ROLE_PERMISSIONS.get(role, frozenset()))


def has_permission(role: Role, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, frozenset())
