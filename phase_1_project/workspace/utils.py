def find_max(arr):

    ans = 0

    for num in arr:
        ans = max(ans, num)

    return ans


def average(arr):

    return sum(arr) / len(arr)