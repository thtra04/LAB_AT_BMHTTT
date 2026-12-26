package week_05;

import java.awt.Dimension;
import java.awt.Font;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.SwingUtilities;
import javax.swing.UIManager;

/** Phần 3 - Menu chính của LAB 5: Hàm băm, Chứng chỉ số X.509, BCrypt. */
public class frm_Menu extends JFrame {

    public frm_Menu() {
        setTitle("LAB 5 - Hàm băm | Hoàng Thanh Trà - 1150080120 - 11CNPM2");
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        buildUI();
        pack();
        setLocationRelativeTo(null);
    }

    private void buildUI() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(18, 20, 18, 20));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(6, 6, 6, 6);
        g.fill = GridBagConstraints.HORIZONTAL;
        g.anchor = GridBagConstraints.WEST;

        JLabel title = new JLabel("LAB 5 - HÀM BĂM, CHỨNG CHỈ SỐ, BCRYPT");
        title.setFont(new Font("Segoe UI", Font.BOLD, 20));
        g.gridx = 0; g.gridy = 0; g.gridwidth = 3; g.weightx = 1;
        root.add(title, g);

        JLabel hint = new JLabel("Chọn bài để mở form tương ứng:");
        g.gridy = 1;
        root.add(hint, g);

        g.gridwidth = 1; g.weightx = 0;
        addButton(root, g, 0, 2, "5.1 MD5", () -> new frm_MD5().setVisible(true));
        addButton(root, g, 1, 2, "5.2 SHA", () -> new frm_SHA().setVisible(true));
        addButton(root, g, 2, 2, "5.3 File Hash", () -> new frm_FileHash().setVisible(true));
        addButton(root, g, 0, 3, "5.4 Chứng chỉ X.509", () -> new frm_SSL().setVisible(true));
        addButton(root, g, 1, 3, "5.5 BCrypt", () -> new frm_BCrypt().setVisible(true));
        addButton(root, g, 2, 3, "Kết nối SQL Server", () -> new frm_KetNoiSQL().setVisible(true));
        addButton(root, g, 0, 4, "Xem lịch sử băm", () -> new frm_LichSu().setVisible(true));

        setContentPane(root);
    }

    private void addButton(JPanel root, GridBagConstraints g, int x, int y, String text, Runnable action) {
        JButton b = new JButton(text);
        b.setPreferredSize(new Dimension(200, 32));
        b.addActionListener(e -> action.run());
        g.gridx = x; g.gridy = y;
        root.add(b, g);
    }

    public static void main(String[] args) {
        try {
            UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        } catch (Exception ignored) {
        }
        SwingUtilities.invokeLater(() -> new frm_Menu().setVisible(true));
    }
}
