from nexy.core.models import NexyConfigModel
from nexy.modules.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = [react()]
    useDocs = False
    usePort = 4611
    useTitle = "Nexy Mixed CSR Fixture"
    useVite = True
