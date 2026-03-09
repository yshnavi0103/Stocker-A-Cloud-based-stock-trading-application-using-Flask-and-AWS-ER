class MockVersion:
    def __init__(self, version):
        self.version = version

def require(name):
    return [MockVersion("1.4.1")] # Hardcoded version for razorpay

class DistributionNotFound(Exception):
    pass
