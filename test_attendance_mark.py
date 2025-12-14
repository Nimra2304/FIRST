from attendance_utils import mark_attendance

if __name__ == '__main__':
    name = 'Test_User'
    mark_attendance(name)
    print('Marked', name, 'in attendance.csv')
    with open('attendance.csv','r') as f:
        lines = f.read().strip().splitlines()
        print('Last 5 lines:')
        for line in lines[-5:]:
            print(line)
