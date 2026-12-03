"""종목 예산 비교. 금액 단위 만 원. 모든 예산·포트폴리오 입력은 연구 가정."""
from fractions import Fraction as F

sleeve = 1000
targets = (sleeve * F(4, 100), F(sleeve, 20), 6 / F(30, 100))
first_share = F(3, 10)


def first_order(target, held=0, event_cap=None, cash=50):
    budget = max(0, target - held)  # 새 계획 시작 시점
    amount = min(budget * first_share, cash)
    if event_cap is not None:
        amount = min(amount, max(0, event_cap - held))
    return amount


def share_cash(requests, cash):
    total = sum(requests)
    ratio = min(1, cash / total) if total else 0
    return [request * ratio for request in requests]


if __name__ == "__main__":
    assert targets == (40, 50, 20)
    for held, cap, expected in [
        (0, 10, (10, 10, 6)), (0, None, (12, 15, 6)),
        (6, 10, (4, 4, 4)), (6, None, (F("10.2"), F("13.2"), F("4.2"))),
    ]:
        sizes = tuple(first_order(t, held, cap) for t in targets)
        assert sizes == expected
        print(held, cap, tuple(map(float, sizes)))
    for t in targets:
        amounts = share_cash([first_order(t), F(9)], 12)
        assert sum(amounts) == 12
        print("동시 후보", tuple(round(float(a), 2) for a in amounts))
    assert tuple(6 / F(d, 100) for d in (20, 30, 40)) == (30, 20, 15)
    assert first_order(3 / F("0.30")) == 3
    for entry in ("248.30", "239.00"):
        price_return = F("234.79") / F(entry) - 1
        print(entry, [round(float(first_order(t, event_cap=10) * 10000 * price_return)) for t in targets])
