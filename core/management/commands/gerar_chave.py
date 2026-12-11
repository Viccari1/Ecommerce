from django.core.management.base import BaseCommand
from django.core.management.utils import get_random_secret_key


class Command(BaseCommand):
    help = "Gera uma SECRET_KEY aleatória para configurar no arquivo .env."

    def handle(self, *args, **options):
        private_key = get_random_secret_key()
        self.stdout.write("Adicione a seguinte linha no arquivo .env na raiz do projeto:")
        self.stdout.write(f"SECRET_KEY={private_key}")
