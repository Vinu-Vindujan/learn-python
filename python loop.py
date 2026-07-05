start = int(input('enter the starting number:'))
stop = int(input('enter the final number:'))

if start>=stop:
    print('invalied input')
else:
    if start<=0:
        stop=stop+(start-1)
    
    for i in range(stop+1,start,-1):
        for r in range(start,i):
            print('*',end = ' ')
        print()

    for i in range(start,stop+2):
        for r in range(start,i):
            print('*',end = ' ')
        print()
        
    for i in range(start-1,stop):
        for r in range(stop-i,1,-1):
            print(" ",end=' ')
        for k in range(start-1,i+1):
            print('*',end=' ')
            
        print()
#abcd
