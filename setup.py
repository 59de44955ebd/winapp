from setuptools import setup

setup(
    name='winapp',
    version='0.1.0',
    description='Simple Python GUI toolkit for Windows',
    url='https://github.com/59de44955ebd/winapp',
    author='59de44955ebd',
    packages=[
        'winapp',
        'winapp.controls',
        'winapp.controls_themed',
        'winapp.custom_controls',
        'winapp.utils',
    ],
)
