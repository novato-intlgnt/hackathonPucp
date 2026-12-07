"""Train the causal 08C reference against the shared chronological controls."""
from phase08c import RegionalTask
from phase08b_session13 import ROOT, main
from hackathonpucp.ref01 import ReferenceUNet


class ReferenceTask(RegionalTask):
    sources = (*RegionalTask.sources, ROOT / "experiments/phase08c_ref01.py",
               ROOT / "src/hackathonpucp/ref01.py", ROOT / "src/hackathonpucp/rfpl.py")

    def model(self, fitted, terrain_channels):
        return ReferenceUNet(fitted.grid, terrain_channels, self.settings)


if __name__ == "__main__":
    main(config_name="phase08c_ref01", task_type=ReferenceTask)
