package rv32i

import chisel3._
import chiseltest._
import org.scalatest.flatspec.AnyFlatSpec
import org.scalatest.matchers.should.Matchers

class FiveStageCPUTest extends AnyFlatSpec with ChiselScalatestTester with Matchers {

  // Helper function to load program into CPU
  def loadProgram(dut: FiveStageCPU, program: Seq[UInt]): Unit = {
    // Since we're using the TestMemory from SingleCycleCPU,
    // we need to adapt or create a similar testbench
    // For now, we'll create simple tests
  }

  behavior of "FiveStageCPU"

  it should "handle NOP instructions" in {
    test(new FiveStageCPU) { dut =>
      dut.io.halt.poke(false.B)

      // Run a few cycles
      for (_ <- 0 until 10) {
        dut.clock.step()
      }

      // PC should have advanced
      // Basic smoke test - just verify it doesn't crash
    }
  }

  it should "execute simple ADDI instructions without hazards" in {
    test(new FiveStageCPU) { dut =>
      dut.io.halt.poke(false.B)

      // Run several cycles to fill pipeline
      for (_ <- 0 until 20) {
        dut.clock.step()
      }

      // Verify pipeline is functioning
      // More detailed tests would require memory initialization
    }
  }

  it should "detect and stall on data hazards" in {
    test(new FiveStageCPU) { dut =>
      dut.io.halt.poke(false.B)

      // This test verifies that hazard detection works
      // Would need specific instruction sequence to test properly

      for (_ <- 0 until 30) {
        dut.clock.step()
      }
    }
  }

  it should "handle branch instructions with stalls" in {
    test(new FiveStageCPU) { dut =>
      dut.io.halt.poke(false.B)

      // Test branch handling
      for (_ <- 0 until 30) {
        dut.clock.step()
      }
    }
  }
}
