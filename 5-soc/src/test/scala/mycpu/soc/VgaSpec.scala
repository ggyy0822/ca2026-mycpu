// SPDX-License-Identifier: MIT
package mycpu.soc

import chisel3._
import chisel3.simulator.scalatest.ChiselSim
import mycpu.common.MemMap
import org.scalatest.flatspec.AnyFlatSpec

class VgaSpec extends AnyFlatSpec with ChiselSim {
  "The VGA" should "align scaled pixels and syncs, and defer a new swap at the vblank boundary" in {
    simulate(new Vga(pixelDiv = 1)) { c =>
      val req = c.io.port.req
      req.valid.poke(false.B)
      req.bits.addr.poke(0.U)
      req.bits.wdata.poke(0.U)
      req.bits.wstrb.poke(0.U)
      c.reset.poke(true.B)
      c.clock.step(2)
      c.reset.poke(false.B)

      def write(offset: Int, value: Long): Unit = {
        req.valid.poke(true.B)
        req.bits.addr.poke((MemMap.vgaBase + offset).U)
        req.bits.wdata.poke(value.U)
        req.bits.wstrb.poke(15.U)
        c.clock.step()
        req.valid.poke(false.B)
        req.bits.wstrb.poke(0.U)
      }
      def read(offset: Int): BigInt = {
        req.bits.addr.poke((MemMap.vgaBase + offset).U)
        c.io.port.resp.bits.rdata.peek().litValue
      }
      val framePixels              = 800 * 525
      def at(x: Int, y: Int): Unit = {
        val now      = c.io.video.y.peek().litValue.toInt * 800 + c.io.video.x.peek().litValue.toInt
        val distance = (y * 800 + x - now + framePixels) % framePixels
        if (distance > 0) c.clock.step(distance)
        c.io.video.x.expect(x.U)
        c.io.video.y.expect(y.U)
      }

      write(MemMap.Vga.Palette + 4, 0xff0000)
      write(MemMap.Vga.Palette + 8, 0x00ff00)
      write(MemMap.Vga.Buffer0, 0x22222221)
      write(MemMap.Vga.Buffer1, 0x11111112)
      write(MemMap.Vga.Ctrl, 1)
      at(0, 0)
      c.io.video.active.expect(true.B)
      c.io.video.rgb.expect(0xff0000.U)
      at(3, 0)
      c.io.video.rgb.expect(0xff0000.U)
      at(4, 0)
      c.io.video.rgb.expect(0x00ff00.U)
      at(0, 3)
      c.io.video.rgb.expect(0xff0000.U)
      at(640, 3)
      c.io.video.active.expect(false.B)
      c.io.video.rgb.expect(0.U)
      at(655, 3)
      c.io.video.hsync.expect(true.B)
      at(656, 3)
      c.io.video.hsync.expect(false.B)
      at(751, 3)
      c.io.video.hsync.expect(false.B)
      at(752, 3)
      c.io.video.hsync.expect(true.B)

      // The scan is one pixel ahead of the output: this edge starts vblank.
      at(798, 479)
      val framesBefore = read(MemMap.Vga.Frame)
      write(MemMap.Vga.Ctrl, 3)
      assert(read(MemMap.Vga.Frame) == framesBefore + 1)
      assert(read(MemMap.Vga.Swaps) == 0)
      assert((read(MemMap.Vga.Status) & 6) == 4)
      at(0, 490)
      c.io.video.vsync.expect(false.B)
      at(0, 492)
      c.io.video.vsync.expect(true.B)
      at(798, 479)
      c.clock.step()
      assert(read(MemMap.Vga.Swaps) == 1)
      assert((read(MemMap.Vga.Status) & 6) == 2)
      at(0, 0)
      c.io.video.rgb.expect(0x00ff00.U)
    }
  }
}
