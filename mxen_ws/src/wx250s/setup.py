import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'wx250s'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*')),
    ],
    package_data={'': ['py.typed']},
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='20595942',
    maintainer_email='20595942@student.curtin.edu.au',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'homing=wx250s.homingnode:main',
            'gripper=wx250s.grippernode:main',
            'joint_state=wx250s.joint_state_node:main',
            'joint_ptp=wx250s.joint_ptp_node:main',
        ],
    },
)
