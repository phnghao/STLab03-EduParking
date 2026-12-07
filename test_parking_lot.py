"""Unit test cho PHẦN B (REQ-06 đến REQ-12): lớp ParkingLot có state."""
from datetime import datetime, timedelta

import pytest

from parking_app import ParkingLot

IN_TIME = datetime(2026, 3, 1, 8, 0)
OUT_TIME = datetime(2026, 3, 1, 10, 30)


class ParkingLotCase:
    """Setup/Teardown dùng chung: mỗi test nhận một bãi xe mới sức chứa 2."""

    def setup_method(self):
        self.lot = ParkingLot(2)

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot.debts.clear()
        self.lot.blacklist.clear()


class TestReq06CanEnterAndNotAllowed(ParkingLotCase):
    def test_positive_valid_plate_can_enter(self):
        plate = "59A-12345"                    # Arrange
        allowed = self.lot.can_enter(plate)    # Act
        assert allowed is True                 # Assert

    def test_negative_blacklisted_plate_rejected_and_keeps_state(self):
        plate = "59A-12345"                    # Arrange
        self.lot.blacklist.add(plate)
        assert not self.lot.can_enter(plate)
        with pytest.raises(ValueError, match="NOT_ALLOWED"):  # Act
            self.lot.check_in(plate, "MOTORBIKE", IN_TIME)
        assert self.lot.occupied == 0          # Assert
        assert self.lot.inside == {}
        assert self.lot.debts == {}
        assert self.lot.blacklist == {"59A-12345"}
        assert self.lot.revenue == 0

    def test_negative_invalid_plate_check_in_raises_and_keeps_state(self):
        plate = "59a-12345"                    # Arrange
        with pytest.raises(ValueError, match="NOT_ALLOWED"):  # Act
            self.lot.check_in(plate, "MOTORBIKE", IN_TIME)
        assert self.lot.occupied == 0          # Assert
        assert self.lot.inside == {}
        assert self.lot.revenue == 0

    def test_negative_invalid_vehicle_check_in_raises_and_keeps_state(self):
        plate = "59A-12345"                    # Arrange
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):  # Act
            self.lot.check_in(plate, "TRUCK", IN_TIME)
        assert self.lot.occupied == 0          # Assert
        assert self.lot.inside == {}
        assert self.lot.revenue == 0

    @pytest.mark.parametrize("debt, expected", [
        (99_999, True),
        (100_000, False),
        (100_001, False),
    ])
    def test_edge_debt_around_limit(self, debt, expected):
        plate = "59A-12345"                    # Arrange
        self.lot.debts[plate] = debt
        allowed = self.lot.can_enter(plate)    # Act
        assert allowed is expected             # Assert

    def test_edge_debt_at_limit_check_in_raises_and_keeps_state(self):
        plate = "59A-12345"                    # Arrange
        self.lot.debts[plate] = 100_000
        with pytest.raises(ValueError, match="NOT_ALLOWED"):  # Act
            self.lot.check_in(plate, "CAR", IN_TIME)
        assert self.lot.occupied == 0          # Assert
        assert self.lot.inside == {}
        assert self.lot.debts == {"59A-12345": 100_000}
        assert self.lot.revenue == 0


class TestReq07CheckInSuccess(ParkingLotCase):
    def test_positive_check_in_records_vehicle_and_increments_occupied(self):
        plate = "59A-12345"                    # Arrange
        self.lot.check_in(plate, "MOTORBIKE", IN_TIME)  # Act
        assert self.lot.occupied == 1          # Assert
        assert self.lot.inside == {"59A-12345": ("MOTORBIKE", IN_TIME)}

    def test_positive_multiple_vehicles_check_in(self):
        plate1, plate2 = "59A-12345", "51G-67890"  # Arrange
        self.lot.check_in(plate1, "MOTORBIKE", IN_TIME)  # Act
        self.lot.check_in(plate2, "CAR", IN_TIME)
        assert self.lot.occupied == 2          # Assert
        assert self.lot.inside == {
            "59A-12345": ("MOTORBIKE", IN_TIME),
            "51G-67890": ("CAR", IN_TIME),
        }

    def test_edge_check_in_fills_last_slot(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)  # Arrange
        self.lot.check_in("51G-67890", "CAR", IN_TIME)        # Act
        assert self.lot.occupied == self.lot.capacity         # Assert
        assert "51G-67890" in self.lot.inside


class TestReq08LotFull(ParkingLotCase):
    def test_negative_full_lot_raises_lot_full(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)  # Arrange
        self.lot.check_in("51G-67890", "CAR", IN_TIME)
        with pytest.raises(ValueError, match="LOT_FULL"):     # Act & Assert
            self.lot.check_in("51H-99999", "CAR", IN_TIME)

    def test_negative_full_lot_keeps_all_state_unchanged(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)  # Arrange
        self.lot.check_in("51G-67890", "CAR", IN_TIME)
        expected_inside = dict(self.lot.inside)
        with pytest.raises(ValueError, match="LOT_FULL"):     # Act
            self.lot.check_in("51H-99999", "CAR", IN_TIME)
        assert self.lot.occupied == 2                         # Assert
        assert self.lot.inside == expected_inside
        assert self.lot.debts == {}
        assert self.lot.blacklist == set()
        assert self.lot.revenue == 0

    def test_edge_capacity_one_full_after_single_check_in(self):
        single_lot = ParkingLot(1)                            # Arrange
        single_lot.check_in("59A-12345", "CAR", IN_TIME)
        with pytest.raises(ValueError, match="LOT_FULL"):     # Act
            single_lot.check_in("51G-67890", "CAR", IN_TIME)
        assert single_lot.occupied == 1                       # Assert
        assert single_lot.inside == {"59A-12345": ("CAR", IN_TIME)}


class TestReq09AlreadyInside(ParkingLotCase):
    def test_negative_already_inside_raises(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)  # Arrange
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):  # Act & Assert
            self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)

    def test_negative_already_inside_keeps_occupied_and_state_unchanged(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)  # Arrange
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):  # Act
            self.lot.check_in("59A-12345", "CAR", OUT_TIME)
        assert self.lot.occupied == 1                         # Assert
        assert self.lot.inside == {"59A-12345": ("MOTORBIKE", IN_TIME)}
        assert self.lot.debts == {}
        assert self.lot.blacklist == set()
        assert self.lot.revenue == 0

    def test_edge_plate_can_reenter_after_check_out(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)  # Arrange
        self.lot.check_out("59A-12345", OUT_TIME)
        later = OUT_TIME + timedelta(hours=1)
        self.lot.check_in("59A-12345", "MOTORBIKE", later)    # Act
        assert self.lot.occupied == 1                         # Assert
        assert self.lot.inside == {"59A-12345": ("MOTORBIKE", later)}


class TestReq10CheckOut(ParkingLotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)

    def test_positive_check_out_returns_fee_and_updates_state(self):
        time_out = OUT_TIME                                   # Arrange (2h30 -> 3h -> 5.000đ)
        fee = self.lot.check_out("59A-12345", time_out)       # Act
        assert fee == 5_000                                   # Assert
        assert self.lot.occupied == 0
        assert self.lot.inside == {}
        assert self.lot.revenue == 5_000

    def test_positive_revenue_accumulates_across_check_outs(self):
        self.lot.check_in("51G-67890", "CAR", IN_TIME)        # Arrange
        fee1 = self.lot.check_out("59A-12345", datetime(2026, 3, 1, 13, 0))  # 5h -> 7.000đ
        fee2 = self.lot.check_out("51G-67890", datetime(2026, 3, 1, 11, 0))  # Act: 3h -> 30.000đ
        assert fee1 == 7_000                                  # Assert
        assert fee2 == 30_000
        assert self.lot.revenue == 37_000
        assert self.lot.occupied == 0
        assert self.lot.inside == {}

    def test_negative_check_out_invalid_time_raises_and_keeps_state(self):
        invalid_out = datetime(2026, 3, 1, 7, 30)             # Arrange
        with pytest.raises(ValueError, match="INVALID_TIME"):  # Act
            self.lot.check_out("59A-12345", invalid_out)
        assert self.lot.occupied == 1                         # Assert
        assert self.lot.inside == {"59A-12345": ("MOTORBIKE", IN_TIME)}
        assert self.lot.revenue == 0

    def test_edge_car_exact_120_minutes_charges_two_hours(self):
        self.lot.check_in("51G-67890", "CAR", IN_TIME)        # Arrange
        fee = self.lot.check_out("51G-67890", datetime(2026, 3, 1, 10, 0))  # Act (120 phút -> 2h)
        assert fee == 20_000                                  # Assert
        assert self.lot.revenue == 20_000
        assert self.lot.occupied == 1


class TestReq11NotInside(ParkingLotCase):
    def test_negative_check_out_unknown_plate_raises_and_keeps_state(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)  # Arrange
        with pytest.raises(ValueError, match="NOT_INSIDE"):   # Act
            self.lot.check_out("51G-67890", OUT_TIME)
        assert self.lot.occupied == 1                         # Assert
        assert self.lot.inside == {"59A-12345": ("MOTORBIKE", IN_TIME)}
        assert self.lot.revenue == 0

    def test_negative_second_check_out_raises_not_inside(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)  # Arrange
        self.lot.check_out("59A-12345", OUT_TIME)
        with pytest.raises(ValueError, match="NOT_INSIDE"):   # Act
            self.lot.check_out("59A-12345", OUT_TIME)
        assert self.lot.occupied == 0                         # Assert
        assert self.lot.inside == {}
        assert self.lot.revenue == 5_000

    def test_edge_check_out_from_empty_lot_raises_not_inside(self):
        plate = "59A-12345"                                   # Arrange
        with pytest.raises(ValueError, match="NOT_INSIDE"):   # Act
            self.lot.check_out(plate, OUT_TIME)
        assert self.lot.occupied == 0                         # Assert
        assert self.lot.inside == {}
        assert self.lot.revenue == 0


class TestReq12LostTicket(ParkingLotCase):
    def test_positive_lost_ticket_adds_surcharge_to_fee_and_revenue(self):
        self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)  # Arrange
        fee = self.lot.check_out("59A-12345", datetime(2026, 3, 1, 9, 30), lost_ticket=True)  # Act
        assert fee == 55_000                                  # Assert
        assert self.lot.revenue == 55_000
        assert self.lot.occupied == 0
        assert self.lot.inside == {}

    def test_positive_lost_ticket_accumulates_with_previous_revenue(self):
        self.lot.check_in("51G-67890", "CAR", IN_TIME)        # Arrange
        self.lot.check_out("51G-67890", datetime(2026, 3, 1, 9, 30))  # 2h CAR -> 20.000đ
        self.lot.check_in("59A-12345", "MOTORBIKE", IN_TIME)
        fee = self.lot.check_out("59A-12345", datetime(2026, 3, 1, 8, 30), lost_ticket=True)  # Act
        assert fee == 55_000                                  # Assert
        assert self.lot.revenue == 75_000
        assert self.lot.occupied == 0

    def test_edge_lost_ticket_with_capped_car_fee(self):
        self.lot.check_in("51G-67890", "CAR", IN_TIME)        # Arrange
        out_25h = IN_TIME + timedelta(hours=25)
        fee = self.lot.check_out("51G-67890", out_25h, lost_ticket=True)  # Act (200k trần + 50k)
        assert fee == 250_000                                 # Assert
        assert self.lot.revenue == 250_000
        assert self.lot.occupied == 0
        assert self.lot.inside == {}
