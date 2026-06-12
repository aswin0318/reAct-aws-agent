import boto3

from langchain_aws import ChatBedrock

from langchain.tools import tool

from langgraph.prebuilt import create_react_agent


llm = ChatBedrock(
    model_id="amazon.nova-lite-v1:0",
    region_name="us-east-1",
    model_kwargs={
        "temperature": 0
    }
)


@tool
def list_ec2_instances() -> str:
    """
    List all EC2 instance IDs.
    """

    ec2 = boto3.client(
        "ec2",
        region_name="us-east-1"
    )

    response = ec2.describe_instances()

    instances = []

    for reservation in response["Reservations"]:

        for instance in reservation["Instances"]:

            instances.append(
                instance["InstanceId"]
            )

    if not instances:

        return "No EC2 instances found."

    return "\n".join(instances)


@tool
def get_ec2_details(
    instance_id: str
) -> str:
    """
    Get EC2 instance details.
    """

    ec2 = boto3.client(
        "ec2",
        region_name="us-east-1"
    )

    response = ec2.describe_instances(
        InstanceIds=[
            instance_id
        ]
    )

    instance = response[
        "Reservations"
    ][0][
        "Instances"
    ][0]

    return (
        f"Instance ID: {instance_id}\n"
        f"State: {instance['State']['Name']}\n"
        f"Type: {instance['InstanceType']}\n"
        f"Public IP: "
        f"{instance.get('PublicIpAddress', 'None')}"
    )


@tool
def get_security_groups(
    instance_id: str
) -> str:
    """
    Get security groups attached to an EC2 instance.
    """

    ec2 = boto3.client(
        "ec2",
        region_name="us-east-1"
    )

    response = ec2.describe_instances(
        InstanceIds=[
            instance_id
        ]
    )

    instance = response[
        "Reservations"
    ][0][
        "Instances"
    ][0]

    results = []

    for sg in instance[
        "SecurityGroups"
    ]:

        sg_id = sg["GroupId"]

        sg_details = ec2.describe_security_groups(
            GroupIds=[
                sg_id
            ]
        )

        group = sg_details[
            "SecurityGroups"
        ][0]

        results.append(
            f"Security Group: "
            f"{group['GroupName']}"
        )

        for permission in group[
            "IpPermissions"
        ]:

            port = permission.get(
                "FromPort",
                "All"
            )

            for ip_range in permission.get(
                "IpRanges",
                []
            ):

                results.append(
                    f"Port {port} "
                    f"open to "
                    f"{ip_range['CidrIp']}"
                )

    return "\n".join(results)


@tool
def get_attached_iam_role(
    instance_id: str
) -> str:
    """
    Get IAM role attached to EC2 instance.
    """

    ec2 = boto3.client(
        "ec2",
        region_name="us-east-1"
    )

    response = ec2.describe_instances(
        InstanceIds=[
            instance_id
        ]
    )

    instance = response[
        "Reservations"
    ][0][
        "Instances"
    ][0]

    profile = instance.get(
        "IamInstanceProfile"
    )

    if not profile:

        return "No IAM role attached."

    return profile["Arn"]


tools = [
    list_ec2_instances,
    get_ec2_details,
    get_security_groups,
    get_attached_iam_role
]


agent = create_react_agent(
    model=llm,
    tools=tools,
    prompt="""
You are an AWS Security Agent.

Investigate AWS resources step by step.

Always gather enough information before
answering.

You may call multiple tools.

Think carefully before deciding which
tool to use next.

When analyzing EC2 security:

1. Find EC2 instances.
2. Inspect instance details.
3. Inspect security groups.
4. Inspect IAM roles.
5. Produce findings.

Never invent AWS information.
"""
)


def ask_agent(
    query: str
) -> str:

    response = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    query
                )
            ]
        }
    )

    return response[
        "messages"
    ][-1].content