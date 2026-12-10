import time
import ntptime


class ClockTask:

    def __init__(self):

        self.last_good_time = None

    def _is_dst(self, year, month, day, weekday):

        # Central Time uses DST from:
        # Second Sunday in March
        # through first Sunday in November

        if month < 3 or month > 11:
            return False

        if month > 3 and month < 11:
            return True

        # Find the Sunday dates for March and November

        if month == 3:

            # Find second Sunday
            first_day = time.mktime(
                (year, 3, 1, 0, 0, 0, 0, 0)
            )

            first_weekday = time.localtime(first_day)[6]

            days_until_sunday = (
                7 - first_weekday
            ) % 7

            second_sunday = (
                1 + days_until_sunday + 7
            )

            return day >= second_sunday

        if month == 11:

            # Find first Sunday
            first_day = time.mktime(
                (year, 11, 1, 0, 0, 0, 0, 0)
            )

            first_weekday = time.localtime(first_day)[6]

            days_until_sunday = (
                7 - first_weekday
            ) % 7

            first_sunday = (
                1 + days_until_sunday
            )

            return day < first_sunday

        return False

    def _utc_to_central(self, utc_time):

        year = utc_time[0]
        month = utc_time[1]
        day = utc_time[2]

        hour = utc_time[3]
        minute = utc_time[4]
        second = utc_time[5]

        weekday = utc_time[6]

        if self._is_dst(
            year,
            month,
            day,
            weekday
        ):

            offset_hours = -5

        else:

            offset_hours = -6

        central_timestamp = time.mktime(
            (
                year,
                month,
                day,
                hour,
                minute,
                second,
                weekday,
                0
            )
        ) + (offset_hours * 3600)

        return time.localtime(
            central_timestamp
        )

    def run(self):

        print()
        print("START CLOCK")

        print("  Synchronizing time with NTP...")

        try:

            ntptime.settime()

            utc_time = time.gmtime()

            central_time = self._utc_to_central(
                utc_time
            )

            self.last_good_time = central_time

            print(
                "  NTP synchronization successful."
            )

            print(
                "  UTC:",
                "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(
                    utc_time[0],
                    utc_time[1],
                    utc_time[2],
                    utc_time[3],
                    utc_time[4],
                    utc_time[5]
                )
            )

            print(
                "  Central:",
                "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(
                    central_time[0],
                    central_time[1],
                    central_time[2],
                    central_time[3],
                    central_time[4],
                    central_time[5]
                )
            )

            return {
                "success": True,
                "update": True,
                "data": {
                    "utc_time": utc_time,
                    "central_time": central_time
                },
                "error": None
            }

        except Exception as e:

            print()
            print("  NTP synchronization FAILED.")
            print("  Error:", e)

            return {
                "success": False,
                "update": False,
                "data": None,
                "error": str(e)
            }