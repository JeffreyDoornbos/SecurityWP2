import os
from base64 import b64encode, b64decode
from argon2 import PasswordHasher

#This is a copy of the hasher class in src.hasher used for inserting the default users. Feel free to remove this file when no longer necessary
class Hasher:
    __salt: bytes

    def __init__(self, salt:str|bytes|None=None):
        self.__set_salt(salt)

    def __set_salt(self, salt:str|bytes|None):
        if salt:
            self.__salt = salt if type(salt) == bytes else self.encode(salt)
        else:
            self.__salt = self.generate_salt()

    def hash_password(self, password:str, salt:str|bytes|None=None):
        hasher = PasswordHasher()
        if salt:
            self.__set_salt(salt)
        return hasher.hash(password, salt=self.__salt)

    def generate_salt(self, length:int=32):
        return os.urandom(length)
    
    def encode(self, str:str|None=None):
        if not str:
            str = self.decode()
        encoded = str.encode()
        b64 = b64decode(encoded)
        return b64
    
    def decode(self, bytes:bytes|None=None):
        if not bytes:
            bytes = self.__salt
        b64 = b64encode(bytes)
        decoded = b64.decode()
        return decoded

