class FileManager:
    def __init__(self, sftp_client):
        self.sftp = sftp_client

    def list_files(self, remote_path):
        return self.sftp.listdir(remote_path)

    def download_file(self, remote_path, local_path):
        self.sftp.get(remote_path, local_path)

    def upload_file(self, local_path, remote_path):
        self.sftp.put(local_path, remote_path)
