import bcrypt

def hash_password(password: str) -> bytes:
    """
    Hashes a password using bcrypt.

    Args:
    password (str): The password to hash.

    Returns:
    bytes: The hashed password.
    """
    # Generate a salt
    salt = bcrypt.gensalt()
    
    # Hash the password with the salt
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)
    
    return hashed_password

# Example usage
if __name__ == "__main__":
    user_password = "my_secure_password123"
    hashed_password = hash_password(user_password)
    print(f"Original Password: {user_password}")
    print(f"Hashed Password: {hashed_password}")

def check_password(stored_password: bytes, provided_password: str) -> bool:
    """
    Checks if the provided password matches the stored password.

    Args:
    stored_password (bytes): The hashed password stored in the database.
    provided_password (str): The password provided by the user.

    Returns:
    bool: True if the passwords match, False otherwise.
    """
    return bcrypt.checkpw(provided_password.encode('utf-8'), stored_password)

# Example usage
if __name__ == "__main__":
    user_password = "my_secure_password123"
    hashed_password = hash_password(user_password)
    
    # Simulate user login
    login_password = "my_secure_password123"
    if check_password(hashed_password, login_password):
        print("Login successful!")
    else:
        print("Login failed!")
