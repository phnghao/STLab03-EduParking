"""Unit test cho PHẦN A (REQ-01 đến REQ-05): các hàm thuần của EduParking."""
from datetime import datetime

import pytest

from parking_app import is_valid_plate, occupancy_rate, parked_hours, parking_fee


class TestReq01Plate:
    def test_positive_standard_plate_is_valid(self):
        plate = "59A-12345"                    # Arrange
        result = is_valid_plate(plate)         # Act
        assert result                          # Assert

    def test_positive_another_province_plate_is_valid(self):
        plate = "29B-54321"                    # Arrange
        result = is_valid_plate(plate)         # Act
        assert result is True                  # Assert

    @pytest.mark.parametrize("plate", [
        "",
        "59a-12345",
        "59A12345",
        "59A-1234",
        "59A-123456",
        "5A-12345",
        "59AB-12345",
    ])
    def test_negative_invalid_plate_formats(self, plate):
        target = plate                         # Arrange
        result = is_valid_plate(target)        # Act
        assert not result                      # Assert

    @pytest.mark.parametrize("plate, expected", [
        ("00A-00000", True),
        ("99Z-99999", True),
        ("59A-12345\n", False),
    ])
    def test_edge_plate_boundaries(self, plate, expected):
        target = plate                         # Arrange
        result = is_valid_plate(target)        # Act
        assert result is expected              # Assert


class TestReq02ParkedHours:
    BASE_IN = datetime(2026, 3, 1, 8, 0)

    @pytest.mark.parametrize("time_out, expected", [
        (datetime(2026, 3, 1, 8, 30), 1),
        (datetime(2026, 3, 1, 9, 15), 2),
        (datetime(2026, 3, 1, 11, 45), 4),
    ])
    def test_positive_rounds_up_to_full_hours(self, time_out, expected):
        time_in = self.BASE_IN                 # Arrange
        hours = parked_hours(time_in, time_out)  # Act
        assert hours == expected               # Assert

    def test_negative_time_out_before_time_in_raises(self):
        time_in = self.BASE_IN                 # Arrange
        time_out = datetime(2026, 3, 1, 7, 59)
        with pytest.raises(ValueError, match="INVALID_TIME"):  # Act & Assert
            parked_hours(time_in, time_out)

    @pytest.mark.parametrize("time_out, expected", [
        (datetime(2026, 3, 1, 8, 0), 1),
        (datetime(2026, 3, 1, 8, 1), 1),
        (datetime(2026, 3, 1, 8, 59), 1),
        (datetime(2026, 3, 1, 9, 0), 1),
        (datetime(2026, 3, 1, 9, 1), 2),
        (datetime(2026, 3, 1, 10, 0), 2),
    ])
    def test_edge_exact_minute_boundaries(self, time_out, expected):
        time_in = self.BASE_IN                 # Arrange
        hours = parked_hours(time_in, time_out)  # Act
        assert hours == expected               # Assert


class TestReq03MotorbikeFee:
    @pytest.mark.parametrize("hours, expected", [
        (2, 5_000),
        (6, 9_000),
        (20, 30_000),
    ])
    def test_positive_motorbike_fee_by_hours(self, hours, expected):
        vehicle = "MOTORBIKE"                  # Arrange
        fee = parking_fee(vehicle, hours)      # Act
        assert fee == expected                 # Assert

    @pytest.mark.parametrize("hours", [0, -1])
    def test_negative_invalid_hours_raises(self, hours):
        vehicle = "MOTORBIKE"                  # Arrange
        with pytest.raises(ValueError, match="INVALID_HOURS"):  # Act & Assert
            parking_fee(vehicle, hours)

    @pytest.mark.parametrize("hours, expected", [
        (1, 5_000),
        (4, 5_000),
        (5, 7_000),
        (16, 29_000),
        (17, 30_000),
    ])
    def test_edge_motorbike_boundaries(self, hours, expected):
        vehicle = "MOTORBIKE"                  # Arrange
        fee = parking_fee(vehicle, hours)      # Act
        assert fee == expected                 # Assert


class TestReq04CarFee:
    @pytest.mark.parametrize("hours, expected", [
        (1, 20_000),
        (5, 50_000),
        (25, 200_000),
    ])
    def test_positive_car_fee_by_hours(self, hours, expected):
        vehicle = "CAR"                        # Arrange
        fee = parking_fee(vehicle, hours)      # Act
        assert fee == expected                 # Assert

    @pytest.mark.parametrize("vehicle", ["TRUCK", "BICYCLE", ""])
    def test_negative_invalid_vehicle_raises(self, vehicle):
        hours = 2                              # Arrange
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):  # Act & Assert
            parking_fee(vehicle, hours)

    @pytest.mark.parametrize("hours, expected", [
        (2, 20_000),
        (3, 30_000),
        (19, 190_000),
        (20, 200_000),
        (21, 200_000),
    ])
    def test_edge_car_boundaries(self, hours, expected):
        vehicle = "CAR"                        # Arrange
        fee = parking_fee(vehicle, hours)      # Act
        assert fee == expected                 # Assert


class TestReq05OccupancyRate:
    def test_positive_half_full_exact_rate(self):
        occupied, capacity = 5, 10             # Arrange
        rate = occupancy_rate(occupied, capacity)  # Act
        assert rate == 50.0                    # Assert

    def test_positive_repeating_decimal_uses_approx(self):
        occupied, capacity = 1, 3              # Arrange
        rate = occupancy_rate(occupied, capacity)  # Act
        assert rate == pytest.approx(33.3333, abs=1e-4)  # Assert

    @pytest.mark.parametrize("capacity", [0, -5])
    def test_negative_non_positive_capacity_raises(self, capacity):
        occupied = 1                           # Arrange
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):  # Act & Assert
            occupancy_rate(occupied, capacity)

    @pytest.mark.parametrize("occupied, capacity, expected", [
        (0, 10, 0.0),
        (10, 10, 100.0),
    ])
    def test_edge_empty_and_full_lot_rate(self, occupied, capacity, expected):
        target_occ, target_cap = occupied, capacity  # Arrange
        rate = occupancy_rate(target_occ, target_cap)  # Act
        assert rate == expected                # Assert
