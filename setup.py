from setuptools import setup, find_packages

setup(
    name='migflala',
    version='0.1.0',
    description='Migration for Flask Like Laravel',
    packages=find_packages(),
    install_requires=[
        'Flask>=2.0.0',
    ],
)