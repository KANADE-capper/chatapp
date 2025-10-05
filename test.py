nums = [7,1,0,2,3]
print(nums)

nums.sort()
print(nums)

nums.sort(reverse=True)
print(nums)

func = lambda x: x**2
print(func(2))

add = lambda a,b: a+b
print(add(3,5))

people = [
    ["kanade",True, 14],
    ["haruto",True, 16],
    ["rinku",False, 20],
    ["karby",False, 8],
    ["mario",False, 32]
]
people.sort(key=lambda w,: (w[1],w[2]),reverse=True)
print(people)