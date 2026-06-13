start = int(input('enter the starting number:'))
stop = int(input('ente the final number:'))

for i in range(start+1,stop+2):
    for r in range(start,i):
        print(r,end = '')
    print()