import boto3

from app.config import AWS_REGION, DYNAMODB_ENDPOINT_URL


def get_dynamodb_resource():
    kwargs = {"region_name": AWS_REGION}

    if DYNAMODB_ENDPOINT_URL:
        # DynamoDB Local não valida credenciais, mas o boto3 exige que algo esteja presente.
        kwargs.update(
            endpoint_url=DYNAMODB_ENDPOINT_URL,
            aws_access_key_id="local",
            aws_secret_access_key="local",
        )

    return boto3.resource("dynamodb", **kwargs)
