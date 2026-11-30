import re
from datetime import timedelta


def parse_duration(duration_str):
    time_block = {
        "D": 0,
        "H": 0,
        "M": 0,
        "S": 0
    }
    try:
        # Remove 'PT' from the duration string
        duration_no_PT = re.sub(r"^PT", "", duration_str)
        # Creates a list with only the numbers in the duration string.
        nums = re.findall(r"\d+", duration_no_PT)
        # Creates a list with only the letters in the duration string.
        letters = re.findall(r"[a-zA-Z]+", duration_no_PT)
        # input(letters)
        # Fill with zeroes each number in the list if the length is les than 2
        nums_list = [num.zfill(2) for num in nums]
        # Add the '%' to each letter in the list
        # letters_list = [f"%{letter}" for letter in letters]
        # input(letters_list)
        num_letter_lst = list(zip(nums, letters))
        # input(num_letter_lst)
        for num, letter in num_letter_lst:
            # input(num)
            # input(letter)
            time_block[letter] = int(num)
        # Transform the numbers list into a string, separating the items by ':'
        duration_rt = ":".join(nums_list)
        # Transform the letters list into a string, separating the items by ':'
        # format_rt = ":".join(letters_list)
        # input(format_rt)
        # Calculate the duration in time format.
        # duration_datetime = datetime.strptime(duration_rt, format_rt) # .time()
        # input(duration_time)
        duration = timedelta(days=time_block["D"], hours=time_block["H"], minutes=time_block["M"], seconds=time_block["S"])
        # Returns the duration in time format.
        return duration_rt, duration
    except re.PatternError as e:
        raise e.msg


def parse_duration_course(duration_str):
    duration_str = duration_str.replace("P", "").replace("T", "")
    components = ["D", "H", "M", "S"]
    values = {"D": 0, "H": 0, "M": 0, "S": 0}

    input(duration_str)

    for component in components:
        input(component)
        for component in duration_str:
            input(component)
            value, duration_str = duration_str.split(component)
            input(duration_str)
            input(value)
            values[component] = value
    total_duration = timedelta(
        days=values["D"], hours=values["H"], minutes=values["M"], seconds=values["S"]
    )
    return total_duration


def get_video_type(row):
    duration_str, duration_delta = parse_duration(row["Duration"])
    # input(duration_str)
    # input(duration_delta.total_seconds())
    row["Duration"] = duration_str
    row["Video_Type"] = "Short" if duration_delta.total_seconds() < 60 else "Long"
    # print(row)
    return row
    # input(datetime.min)
    # input(datetime.min + duration_td)
    # dur = (datetime.min + duration_td)

    # dur_h = re.findall(r"[H,D]", duration_str)
    # if len(dur_h) > 0:
    #     video_type = "Large"
    # else:
    #     video_type = "Short"
    # return video_type


if __name__ == "__main__":
    orig_duration = "PT33S"
    # duration = parse_duration(orig_duration)
    # print(duration)
    # duration_course = parse_duration_course(orig_duration)
    # print(duration_course)
    row = {
        "Duration": orig_duration,
        "Video_Type": "N/A"
    }
    video_type = get_video_type(row)
    # print(video_type)
