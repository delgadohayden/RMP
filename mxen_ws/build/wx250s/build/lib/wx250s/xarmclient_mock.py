class XArm:

    def home(self):
        print('[MOCK] homing robot')

    def get_joints(self):
        # Returns dummy joint angles in degrees
        return [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

    def set_joints(self, angles):
        print(f'[MOCK] moving joints to {angles}')

    def grip(self, value):
        if value == 1:
            print('[MOCK] closing gripper')
        else:
            print('[MOCK] opening gripper')