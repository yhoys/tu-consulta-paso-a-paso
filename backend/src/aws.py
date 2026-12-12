"""Clientes de AWS, creados al primer uso y reutilizados entre invocaciones."""

import os
from functools import cache
from typing import Any

import boto3


@cache
def tabla() -> Any:
    return boto3.resource("dynamodb").Table(os.environ["TABLA"])


@cache
def s3() -> Any:
    return boto3.client("s3")


@cache
def polly() -> Any:
    return boto3.client("polly")


@cache
def bedrock() -> Any:
    return boto3.client("bedrock-runtime")
