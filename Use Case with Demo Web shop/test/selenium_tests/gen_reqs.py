import pkg_resources

packages = ['selenium', 'pytest', 'webdriver-manager', 'pandas', 'openpyxl']
with open('requirements.txt', 'w') as f:
    for pkg in packages:
        try:
            version = pkg_resources.get_distribution(pkg).version
            f.write(f"{pkg}=={version}\n")
        except pkg_resources.DistributionNotFound:
            print(f"Warning: {pkg} not found")
