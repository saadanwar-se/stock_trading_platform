from accounts.services.balance_service import BalanceService
from trading.models import PortfolioPosition, TradeOrder


class TradeValidationService:
    def __init__(self):
        self.balance_service = BalanceService()

    def validate(self, order: TradeOrder) -> None:
        if order.side == TradeOrder.Side.BUY:
            balance = self.balance_service.get_balance(order.user)
            if balance.available_amount < order.total_value():
                from core.exceptions import InsufficientBalance

                raise InsufficientBalance()
        else:
            position = PortfolioPosition.objects.filter(
                user=order.user,
                stock=order.stock,
            ).first()
            if not position or position.quantity < order.quantity:
                from core.exceptions import InvalidTrade

                raise InvalidTrade(detail="Insufficient holdings for sell order.")
