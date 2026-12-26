package week_05;

import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.Font;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.security.cert.X509Certificate;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTextArea;
import javax.swing.JTextField;

/** Bài 5.4 - Form tạo chứng chỉ X.509 tự ký (RSA 2048 + SHA256withRSA). */
public class frm_SSL extends JFrame {

    private X509Certificate certificate; // chứng chỉ vừa tạo

    private final JTextField txt_cn = new JTextField("lab5.local");
    private final JTextField txt_o = new JTextField("Truong Dai hoc");
    private final JTextField txt_ou = new JTextField("Khoa CNTT");
    private final JTextField txt_l = new JTextField("Ho Chi Minh");
    private final JTextField txt_st = new JTextField("Ho Chi Minh");
    private final JTextField txt_c = new JTextField("VN");
    private final JButton btn_generate = new JButton("Generate Certificate");
    private final JButton btn_save = new JButton("Save Certificate");
    private final JTextArea txt_info = new JTextArea(6, 48);
    private final JTextArea txt_certificate = new JTextArea(8, 48);
    private final JLabel lbl_status = new JLabel("Nhập thông tin rồi bấm Generate Certificate.");

    public frm_SSL() {
        setTitle("X.509 Certificate | Hoàng Thanh Trà - 1150080120 - 11CNPM2");
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        buildUI();
        pack();
        setLocationRelativeTo(null);

        btn_generate.addActionListener(e -> btn_generateActionPerformed());
        btn_save.addActionListener(e -> btn_saveActionPerformed());
    }

    private void buildUI() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(16, 18, 16, 18));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(5, 6, 5, 6);
        g.anchor = GridBagConstraints.WEST;

        JLabel title = new JLabel("CHỨNG CHỈ X.509 TỰ KÝ (RSA 2048 + SHA256withRSA)");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        g.gridx = 0; g.gridy = 0; g.gridwidth = 4; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(title, g);

        g.gridwidth = 1;
        addPairRow(root, g, 1, "CN (tên miền):", txt_cn, 200, "O (tổ chức):", txt_o, 230);
        addPairRow(root, g, 2, "OU (đơn vị):", txt_ou, 200, "L (thành phố):", txt_l, 230);
        addPairRow(root, g, 3, "ST (tỉnh):", txt_st, 200, "C (quốc gia):", txt_c, 80);

        JPanel btnRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 0));
        btn_generate.setPreferredSize(new Dimension(180, 30));
        btn_save.setPreferredSize(new Dimension(160, 30));
        btnRow.add(btn_generate);
        btnRow.add(btn_save);
        g.gridx = 1; g.gridy = 4; g.gridwidth = 3; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(btnRow, g);

        g.gridwidth = 1; g.gridy = 5; g.gridx = 0; g.weightx = 0; g.anchor = GridBagConstraints.NORTHWEST;
        root.add(new JLabel("Thông tin:"), g);

        txt_info.setLineWrap(true);
        txt_info.setEditable(false);
        txt_info.setFont(new Font("Monospaced", Font.PLAIN, 12));
        JScrollPane spInfo = new JScrollPane(txt_info);
        spInfo.setPreferredSize(new Dimension(540, 118));
        g.gridx = 1; g.gridwidth = 3; g.weightx = 1; g.fill = GridBagConstraints.BOTH;
        root.add(spInfo, g);

        g.gridwidth = 1; g.gridy = 6; g.gridx = 0; g.weightx = 0;
        root.add(new JLabel("PEM:"), g);

        txt_certificate.setLineWrap(false);
        txt_certificate.setEditable(false);
        txt_certificate.setFont(new Font("Monospaced", Font.PLAIN, 12));
        JScrollPane spPem = new JScrollPane(txt_certificate);
        spPem.setPreferredSize(new Dimension(540, 155));
        g.gridx = 1; g.gridwidth = 3; g.weightx = 1; g.fill = GridBagConstraints.BOTH;
        root.add(spPem, g);

        lbl_status.setPreferredSize(new Dimension(540, 38));
        g.gridx = 1; g.gridy = 7; g.gridwidth = 3; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(lbl_status, g);

        setContentPane(root);
    }

    private void addPairRow(JPanel root, GridBagConstraints g, int row,
            String l1, JTextField f1, int w1, String l2, JTextField f2, int w2) {
        g.gridy = row; g.anchor = GridBagConstraints.WEST;
        g.gridx = 0; g.weightx = 0; g.fill = GridBagConstraints.NONE;
        JLabel lb1 = new JLabel(l1); lb1.setPreferredSize(new Dimension(100, 22));
        root.add(lb1, g);

        f1.setPreferredSize(new Dimension(w1, 28));
        g.gridx = 1; g.weightx = 0.5; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(f1, g);

        g.gridx = 2; g.weightx = 0; g.fill = GridBagConstraints.NONE;
        JLabel lb2 = new JLabel(l2); lb2.setPreferredSize(new Dimension(95, 22));
        root.add(lb2, g);

        f2.setPreferredSize(new Dimension(w2, 28));
        g.gridx = 3; g.weightx = 0.5; g.fill = (w2 < 120) ? GridBagConstraints.NONE : GridBagConstraints.HORIZONTAL;
        root.add(f2, g);
    }

    private void btn_generateActionPerformed() {
        try {
            certificate = SSLUtil.generate(txt_cn.getText(), txt_o.getText(), txt_ou.getText(),
                    txt_l.getText(), txt_st.getText(), txt_c.getText());
            txt_info.setText(SSLUtil.describe(certificate));
            txt_info.setCaretPosition(0);
            txt_certificate.setText(SSLUtil.toPem(certificate));
            txt_certificate.setCaretPosition(0);
            lbl_status.setText("<html>Đã tạo chứng chỉ. " + HistoryDao.tryInsertCertificate(certificate) + "</html>");
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, "Không tạo được chứng chỉ: " + ex.getMessage(),
                    "Lỗi", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void btn_saveActionPerformed() {
        if (certificate == null) {
            JOptionPane.showMessageDialog(this, "Hãy Generate Certificate trước.");
            return;
        }
        String path = FileTextIO.saveString(this, txt_certificate.getText(), "lab5_certificate.pem.txt");
        if (path != null) {
            lbl_status.setText("<html>Đã lưu chứng chỉ PEM: " + path + "</html>");
        }
    }
}
