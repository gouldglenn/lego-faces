from setuptools import find_packages, setup

setup(
    name='legofaces',
    version='0.0.1',
    packages=find_packages(
        include=[
            'app',
            'app.*',
            'src',
            'src.*',
            'config',
            'config.*',
            'app.utils',
            'app.utils.*',
        ]
    ),
)
