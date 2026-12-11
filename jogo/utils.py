import os

def create_path(relative_path:str) -> str:
    
    path_elements = relative_path.split("/")
    
    base_path = os.path.abspath(
        os.path.join(__file__, "..")
    )
    
    for element in path_elements:
        base_path = os.path.join(base_path,element)
    
    base_path = os.path.abspath(
        base_path
    )
    return base_path