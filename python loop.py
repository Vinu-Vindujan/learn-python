start = int(input('enter the starting number:'))
stop = int(input('enter the final number:'))

for i in range(stop+1,start,-1):
    for r in range(start,i):
        print(r,end = ' ')
    print()