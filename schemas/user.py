from pydantic import BaseModel


# Pydantic model for validating user data
class RequestUser(BaseModel):
    full_name: str
    username: str
    email: str
    password_hash: str

    # model_config = {
    #     'json_schema_extra': {
    #         'example': {
    #             'full_name': "John Doe",
    #             'username': 'john_doe',
    #             'email': 'john_doe@hotmail.com',
    #             'password': ''
    #         }
    #     }
    # }
